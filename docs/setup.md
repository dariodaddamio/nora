# Setup

Back to main [README](../README.md)

This page installs NORA, connects it to Discord, and saves a first reel. After it you can turn one link into a note with `/save`, or a channel full of links with `/saveall`.

NORA has no hosted version. The bot is a Python program on your computer, and it answers in Discord only while that program runs.

## Before you start

| You need | Why |
| --- | --- |
| Python 3.11 or newer | The audio decoder that NORA pins, `av` 18.0.0, has no build for Python 3.10. |
| [ffmpeg](https://ffmpeg.org/), which includes `ffprobe` | It takes the audio and the still frames out of each reel. Check it with `ffmpeg -version`. |
| An existing Obsidian vault | NORA writes into it. The vault has to be outside the `nora` folder. |
| A Discord server where you can add a bot | You give NORA its commands there. |
| An [OpenRouter](https://openrouter.ai/) key, or [Ollama](https://ollama.com/) | One of them runs the language model that writes the notes. |
| [Tesseract](https://github.com/tesseract-ocr/tesseract), optional | It reads the text on screen. Without it, notes still get frames, but no on-screen text. |

## Install

macOS or Linux:

```bash
git clone https://github.com/dariodaddamio/nora.git
cd nora
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Windows (PowerShell):

```powershell
git clone https://github.com/dariodaddamio/nora.git
cd nora
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

The last command makes `.env`, the file that holds your settings and your secrets. Git ignores it, so it stays on your computer.

## Create the Discord bot

Discord changes its portal now and then, so a label there can differ from the ones below.

1. Open the [Discord Developer Portal](https://discord.com/developers/applications), create a **New Application**, and open its **Bot** page.
2. Use **Reset Token** and copy the token into `.env` as `DISCORD_TOKEN`. Anyone who has this token can act as your bot, so keep it out of commits and screenshots.
3. On the same page, turn on **Message Content Intent**. NORA asks for it as soon as it connects, so without it `bot.py` stops with a `PrivilegedIntentsRequired` error, even if you only use `/save`.
4. Open **OAuth2**, then **URL Generator**. Select the scopes `bot` and `applications.commands`, and the bot permissions **View Channels**, **Send Messages** and **Read Message History**.
5. Open the generated link, choose your server, and add the bot.

`/saveall` checks **View Channels** and **Read Message History** in the channel where you run it, because it reads the old messages there.

## Set the vault and the model

In `.env`, replace the example value of `OBSIDIAN_VAULT_PATH` with the full path of your vault. Use the vault folder itself, not the `.obsidian` folder inside it:

```env
OBSIDIAN_VAULT_PATH=/Users/you/Documents/MyVault
```

Then choose where the language model runs. NORA uses OpenRouter whenever `OPENROUTER_API_KEY` has a value, and Ollama when it is empty.

- **OpenRouter:** create a key on its [Keys page](https://openrouter.ai/keys) and put it in `OPENROUTER_API_KEY`. The default model is `openrouter/free`.
- **Ollama:** leave `OPENROUTER_API_KEY` empty, run `ollama pull llama3.1`, and keep Ollama running while you use NORA. If you pull another model, put its name in `OLLAMA_MODEL`.

[Models, costs and privacy](stack-and-costs.md) compares the two.

## Start the bot

Run this from the `nora` folder with the virtual environment active:

```bash
python bot.py
```

The terminal prints `Logged in as` with the bot's name and then `Slash commands synced.` Leave it open. Start NORA from this folder every time, because it keeps its list of saved links, `processed.json`, in the folder you start it from. Started elsewhere, it begins a new list and saves the same reels again.

## Save your first reel

In your Discord server, run `/save` and paste one link in the `url` field:

```text
/save url:https://www.instagram.com/reel/...
```

NORA first looks up the length of the reel and posts an estimate. The message then updates every 10 seconds, although its numbers move only when a step finishes, so a pause during transcription does not mean that NORA is stuck. At the end you see `✅ NORA finished processing.` and a second message with `Saved note:` and the path. Open the `Instagram Notes` folder in Obsidian to read it.

The first save also downloads the Whisper speech model from Hugging Face, which makes it slower than the ones after it.

## The two commands

### `/save`

`/save` processes one link that starts with `https://instagram.com/` or `https://www.instagram.com/`. The reel needs an audio track with speech, because the note is built from the transcript.

| What happens | What you see |
| --- | --- |
| The link is not an Instagram link | `That does not look like a valid Instagram URL.`, visible only to you |
| Two saves are already running | Discord's "thinking" state until one finishes, and then the usual messages |
| The link was saved before and its note still exists | The path of the existing note, with a runtime of `0s`. Nothing is processed again. |
| The speech is too thin, or does not match the caption | `No transcript detected`, with the reasons and a **Try anyway** button. See [When NORA stops and asks](how-it-works.md#when-nora-stops-and-asks). |
| A step fails | `❌ NORA failed while processing.` and `Failed to process link:` with the cause. See [Troubleshooting](troubleshooting.md). |

NORA compares links character by character. The same reel shared with a different ending, such as `?igsh=...`, counts as a new link and gets a second note. Remove everything from the `?` on before you save if you want to avoid that.

### `/saveall`

`/saveall` goes through the messages of the channel where you run it and saves every Instagram link that it has not saved yet, one after another.

| Option | What it does | Default | Highest value |
| --- | --- | --- | --- |
| `max_messages` | How many messages to read | 500 | 5,000 |
| `max_new_links` | How many new notes to write | 50 | 200 |
| `oldest_first` | Which end of the channel to start from | `True`, the oldest message | |

With the defaults NORA reads the first 500 messages ever posted in the channel, not the latest 500. In a channel with more messages than that, set `oldest_first` to `False` to reach the recent links. The defaults and the highest values are set in [`.env`](configuration.md#saveall).

NORA skips messages written by bots and links that already have an entry in `processed.json`. It updates its reply after every 10 saved notes and finishes with a count:

```text
Done with `/saveall`.
- Scanned messages: 6
- Instagram links found: 5
- Processed new links: 1
- Skipped already-processed/duplicate links: 3
- Failed: 1
- Limits used: max_messages=500, max_new_links=50
```

Reels whose speech is too thin are also counted under `Skipped already-processed/duplicate links`, and `/saveall` does not offer **Try anyway** for them. The reply does not name the links that failed either. The terminal marks each failed run with `status=failed`, and `/save` with a single link gives you the reason in Discord.

A server can have one `/saveall` running at a time. A second one is refused with `A /saveall job is already running for this server.` The command does not work in direct messages. Failed links do not count toward `max_new_links`, and running the command again tries them again.

Discord accepts updates to a command's reply for 15 minutes. A longer `/saveall` keeps writing notes after that, but its final count appears only in the terminal, unless you set [`SAVEALL_FALLBACK_CHANNEL_MESSAGE`](configuration.md#saveall) to `true`.

## Shared servers: where notes live

Every note goes to the vault on the computer that runs `bot.py`, whoever typed the command. NORA has no list of allowed users, so anyone in the server who can use its commands can add notes to your vault and use your model's quota. You can restrict the commands in Discord under **Server Settings**, **Integrations**.

NORA's replies are visible to the channel, and they contain the full path of the note, which often includes your user name on the computer. If you share the server, run the commands in a private channel.

To give someone else the notes, share the vault folder yourself, or let them run their own NORA with their own bot and vault.

## Multi-device

Run one copy of the bot at a time for each Discord bot token. `.env` and `processed.json` are local files that Git ignores, so a second computer starts with neither: create a new `.env` there, set the path of that computer's vault, and copy `processed.json` if you do not want old links saved again. When the vault path differs, NORA looks for each known note by file name in the new `Instagram Notes` folder and updates its list.
