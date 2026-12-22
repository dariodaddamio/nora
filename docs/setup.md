# Setup

Back to main [README](../README.md)

Set up NORA on the computer that holds your Obsidian vault, then save one reel with `/save`. You need no experience with Git, Python or Discord bots, but you will type commands in a terminal: **PowerShell** on Windows, or **Terminal** on macOS and Linux.

NORA has no hosted version. The bot is a Python program on your computer, and it answers in Discord only while that program runs.

## Before you start

| You need | Why |
| --- | --- |
| [Git](https://git-scm.com/downloads) | It downloads NORA. |
| [Python](https://www.python.org/downloads/) 3.11, 3.12, 3.13 or 3.14 | It runs NORA. In December 2026 the download button on python.org gives you 3.15, for which one of NORA's packages, `onnxruntime`, has no version yet. |
| [ffmpeg](https://ffmpeg.org/) 8 or older, with `ffprobe` | It takes the sound and the still frames out of each reel. ffmpeg 9 removed `-vsync`, an option that NORA uses, so with ffmpeg 9 your notes get no frames and no on-screen text. |
| An [Obsidian](https://obsidian.md/) vault | NORA writes your notes into it. The vault has to be outside the `nora` folder. |
| A Discord server where you have the **Manage Server** permission | You add the bot there and give it commands. A new server of your own works well. |
| An [OpenRouter](https://openrouter.ai/) account, or [Ollama](https://ollama.com/) | One of them runs the language model that writes the notes. OpenRouter is a web service, and Ollama runs on your computer. [Stack and costs](stack-and-costs.md) compares them. |
| [Tesseract](https://github.com/tesseract-ocr/tesseract), optional | It reads the text in the frames, which is called optical character recognition (OCR). Without it, notes still get frames, but no on-screen text. |

## Install the programs

Skip a program if you already have it in the right version.

Windows (PowerShell):

```powershell
winget install -e --id Git.Git
winget install -e --id Python.Python.3.13
winget install -e --id Gyan.FFmpeg --version 8.1.2
winget install -e --id tesseract-ocr.tesseract
```

macOS, with [Homebrew](https://brew.sh/):

```bash
brew install git python@3.13 ffmpeg@8 tesseract
brew link --force ffmpeg@8
```

Ubuntu or Debian:

```bash
sudo apt install git python3 python3-venv ffmpeg tesseract-ocr
```

Close the terminal and open a new one, so that it finds the new programs. Then check them:

| Command | What you should see |
| --- | --- |
| `git --version` | Any version |
| `py -3.13 --version` on Windows, `python3.13 --version` on macOS, `python3 --version` on Linux | A version from 3.11 to 3.14 |
| `ffmpeg -version` and `ffprobe -version` | Version 8 or lower |
| `tesseract --version` | Any version, if you installed it |

If the terminal cannot find `ffmpeg` or `ffprobe`, you can put their full paths in NORA's settings file later, as `FFMPEG_PATH` and `FFPROBE_PATH`. For Tesseract the setting is `OCR_TESSERACT_CMD`. On Windows, look for it at `C:\Program Files\Tesseract-OCR\tesseract.exe`.

## Install

These commands download NORA into a new folder named `nora`, make a separate copy of Python for it in `.venv`, and install its packages there. They run that Python by its path, so you do not have to activate anything.

Windows (PowerShell):

```powershell
git clone https://github.com/dariodaddamio/nora.git
cd nora
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

macOS or Linux (on Linux, write `python3` if that is the version you checked):

```bash
git clone https://github.com/dariodaddamio/nora.git
cd nora
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

The last command makes `.env`, the file that holds your settings and your secrets. File managers can hide it, because its name starts with a dot, so open it from the same terminal:

| System | Command |
| --- | --- |
| Windows | `notepad .env` |
| macOS | `open -e .env` |
| Linux | `nano .env` |

You fill it in during the next two sections. Write each value directly after the `=`, without quotes. Git ignores this file, so it stays on your computer unless you share it yourself.

## Create the Discord bot

Discord changes its portal now and then, so a label there can differ from the ones below.

1. Open the [Discord Developer Portal](https://discord.com/developers/applications), create a **New Application**, and open its **Bot** page.
2. Use **Reset Token** and copy the token into `.env`, after `DISCORD_TOKEN=`. Anyone who has this token can act as your bot, so keep it out of commits and screenshots.
3. On the same page, turn on **Message Content Intent** and save the change. NORA asks for it as soon as it connects, so without it `bot.py` stops with a `PrivilegedIntentsRequired` error, even if you only use `/save`.
4. Open **OAuth2**, then **URL Generator**. Select the scopes `bot` and `applications.commands`, and the bot permissions **View Channels**, **Send Messages** and **Read Message History**.
5. Open the generated link in your browser, choose your server, and add the bot.

`/saveall` checks **View Channels** and **Read Message History** in the channel where you run it, because it reads the old messages there.

## Set the vault and the model

If you have no vault yet, create one in Obsidian first. In `.env`, replace the example value of `OBSIDIAN_VAULT_PATH` with the full path of your vault. Use the vault folder itself, not the `.obsidian` folder inside it.

On Windows:

```env
OBSIDIAN_VAULT_PATH=C:\Users\you\Documents\MyVault
```

On macOS:

```env
OBSIDIAN_VAULT_PATH=/Users/you/Documents/MyVault
```

On Linux, the path usually starts with `/home/you/`.

Then choose where the language model runs. NORA uses OpenRouter whenever `OPENROUTER_API_KEY` has a value, and Ollama when it is empty.

- **OpenRouter:** create a key on its [Keys page](https://openrouter.ai/keys) and put it in `OPENROUTER_API_KEY`. The default model is `openrouter/free`. NORA sends the text of each reel to OpenRouter.
- **Ollama:** leave `OPENROUTER_API_KEY` empty, install and start Ollama, and run `ollama pull llama3.1`. Keep Ollama running while you use NORA. If you pull another model, put its name in `OLLAMA_MODEL`.

Save the file.

## Start the bot

Run this from the `nora` folder. In a new terminal, go to that folder first with `cd`.

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe bot.py
```

macOS or Linux:

```bash
.venv/bin/python bot.py
```

The terminal prints `Logged in as` with the bot's name and then `Slash commands synced.` Leave it open, because closing it stops the bot. If you see an error instead, look it up under [The bot does not start](troubleshooting.md#the-bot-does-not-start).

Start NORA from this folder every time, because it keeps its list of saved links, `processed.json`, in the folder you start it from. Started elsewhere, it begins a new list and saves the same reels again.

## Save your first reel

Choose a reel that opens in your browser and in which someone speaks clearly. In your Discord server, run `/save` and paste the link in the `url` field:

```text
/save url:https://www.instagram.com/reel/...
```

Discord shows that the bot is thinking while NORA looks up the length of the reel. NORA then posts an estimate and tries to update it every 10 seconds. The numbers can stand still during a long step such as the transcription, which does not mean that NORA is stuck. The first save also downloads the Whisper speech model from Hugging Face, so it takes longer than the ones after it.

At the end you see `✅ NORA finished processing.` and a second message with `Saved note:` and the path. Open the `Instagram Notes` folder in Obsidian to read it.

If Discord does not offer `/save`, see [The commands do not appear](troubleshooting.md#the-commands-do-not-appear). If Instagram refuses the download, NORA can use your login, as [Instagram refuses the download](troubleshooting.md#instagram-refuses-the-download) explains.

## Collect a channel

If you already share reels in a channel, `/saveall` turns them into notes. Start with a small batch and run this in that channel:

```text
/saveall max_messages:20 max_new_links:2 oldest_first:False
```

NORA reads the latest 20 messages there and stops after two new notes. Look at those notes before you raise the numbers, because every new reel takes several requests to the model, and a paid model charges for each.

## The two commands

### `/save`

`/save` processes one Instagram link, such as `https://www.instagram.com/reel/...`. The note is built from the transcript, so the reel needs a sound track in which Whisper finds some words.

| What happens | What you see |
| --- | --- |
| The link is not an Instagram link | `That does not look like a valid Instagram URL.`, visible only to you |
| Two saves are already running | Discord's "thinking" state until one finishes, and then the usual messages |
| The link was saved before and its note still exists | The path of the existing note, with a runtime of `0s`. NORA does not download the reel or call the model again, but it can ask Instagram for the length of the reel first. |
| The transcript is too thin, or does not match the caption | `No transcript detected`, with the reasons and a **Try anyway** button. See [When NORA stops and asks](how-it-works.md#when-nora-stops-and-asks). |
| A step fails | `❌ NORA failed while processing.` and `Failed to process link:` with the cause. See [Troubleshooting](troubleshooting.md). |

NORA compares links character by character. The same reel shared with a different ending, such as `?igsh=...`, counts as a new link and gets a second note. Remove everything from the `?` on before you save if you want to avoid that.

### `/saveall`

`/saveall` goes through the messages of the channel where you run it and saves the Instagram links that it has not saved yet, one after another.

| Option | What it does | Default | Highest value |
| --- | --- | --- | --- |
| `max_messages` | How many messages to read | 500 | 5,000 |
| `max_new_links` | How many new notes to write | 50 | 200 |
| `oldest_first` | Which end of the channel to start from | `True`, the oldest message | |

With the defaults NORA starts at the oldest message in the channel and reads up to 500. In a channel with more messages than that, set `oldest_first` to `False` to reach the recent links. The defaults and the highest values are set in [`.env`](configuration.md#saveall).

NORA skips messages written by bots and links that already have an entry in `processed.json`. It tries to update its reply after every 10 saved notes and finishes with a count:

```text
Done with `/saveall`.
- Scanned messages: 6
- Instagram links found: 5
- Processed new links: 1
- Skipped already-processed/duplicate links: 3
- Failed: 1
- Limits used: max_messages=500, max_new_links=50
- Latest note: `/Users/you/Documents/MyVault/Instagram Notes/Sourdough Starter Feeding Schedule.md`
```

Reels that the transcript check stops are also counted under `Skipped already-processed/duplicate links`, and `/saveall` does not offer **Try anyway** for them. The reply does not name the links that failed either. The terminal marks each failed run with `status=failed`, and `/save` with a single link gives you the reason in Discord.

A failed link does not count toward `max_new_links` and does not end the run. If the cause affects every reel, such as a wrong key, NORA still downloads and tries each remaining link. Fix the cause and run the command again, and NORA retries the links that it could not save.

A server can have one `/saveall` running at a time. A second one is refused with `A /saveall job is already running for this server.` The command does not work in direct messages.

Discord accepts updates to a command's reply for 15 minutes. A longer `/saveall` keeps going after that, but its final count appears only in the terminal, unless you set [`SAVEALL_FALLBACK_CHANNEL_MESSAGE`](configuration.md#saveall) to `true`.

## Shared servers: where notes live

Every note goes to the vault on the computer that runs `bot.py`, whoever typed the command. NORA has no list of allowed users, so anyone in the server who can use its commands can add notes to your vault and use your model's quota. You can restrict the commands in Discord under **Server Settings**, **Integrations**.

NORA's replies are visible to the channel. After a save they contain the full path of the note, which often includes your user name on the computer. If you share the server, run the commands in a private channel.

To give someone else the notes, share the vault folder yourself, or let them run their own NORA with their own bot and vault.

## Multi-device

Run one copy of the bot at a time for each Discord bot token.

`.env` and `processed.json` are local files that Git ignores, so a second computer starts with neither. To move NORA there:

1. Copy the vault, with its `Instagram Notes` and `Assets` folders.
2. Install NORA and create a new `.env` with the path of that computer's vault.
3. Copy `processed.json` into the new `nora` folder, so that NORA knows which links you saved.

When you use `/save` on an old link, NORA looks for the note by its file name in the new `Instagram Notes` folder and corrects its list. From Windows to macOS or Linux this fails, because NORA cannot take the file name out of a Windows path there. `/save` then makes the note again and can replace the copy you edited, see [File names and your edits](vault-output.md#file-names-and-your-edits). `/saveall` skips every link in the list on any system.
