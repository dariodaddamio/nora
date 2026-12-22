# NORA - Notes for Obsidian from References via AI

NORA is a Discord bot that you run on your own computer: you give it an Instagram reel, and it writes a summarized, tagged note with the full transcript into your Obsidian vault.

[![Python 3.11 to 3.14](https://img.shields.io/badge/python-3.11_to_3.14-blue.svg)](https://www.python.org/downloads/)
[![Discord](https://img.shields.io/badge/chat-Discord-5865F2.svg)](https://discord.com/developers/applications)
[![Obsidian](https://img.shields.io/badge/notes-Obsidian-7C3AED.svg)](https://obsidian.md/)

## Why

Instagram's saved collections are hard to search, so I started sharing reels to channels in my Discord server to find them again later. I rarely did. A Photoshop tutorial, a movie recommendation and a recipe all look the same as a list of links.

NORA reads that list for you. It downloads each reel, transcribes the speech on your computer, reads the text on screen, and asks a language model for a summary. What lands in the vault is a Markdown file you can search by what was said, with tags from one fixed list so that related notes share the same words.

## Quick start

If you have never used Git, Python or a Discord bot, follow [Setup](docs/setup.md) instead. It has the same steps with more detail.

**1. Install the programs.** You need Git, Python 3.11 to 3.14, and ffmpeg 8 or older. Python 3.15 cannot install NORA's packages yet, and with ffmpeg 9 your notes get no frames. [Setup](docs/setup.md#install-the-programs) has the install commands for each system. You also need an Obsidian vault, and a Discord server where you can add a bot.

**2. Download NORA and its packages.**

macOS or Linux (use `python3` if that is your 3.11 to 3.14):

```bash
git clone https://github.com/dariodaddamio/nora.git
cd nora
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Windows (PowerShell):

```powershell
git clone https://github.com/dariodaddamio/nora.git
cd nora
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

**3. Create the Discord bot.** Follow the five steps in [Create the Discord bot](docs/setup.md#create-the-discord-bot). They give you a token, turn on **Message Content Intent**, without which NORA cannot start, and add the bot to your server.

**4. Fill in `.env`.** Open the file in a text editor and set three values:

| Setting | Value |
| --- | --- |
| `DISCORD_TOKEN` | The token from step 3 |
| `OBSIDIAN_VAULT_PATH` | The full path of your vault, outside the `nora` folder, such as `C:\Users\you\Documents\MyVault` or `/Users/you/Documents/MyVault` |
| `OPENROUTER_API_KEY` | A key from [OpenRouter](https://openrouter.ai/keys). To use [Ollama](https://ollama.com/) on your computer instead, leave this empty, start Ollama, and run `ollama pull llama3.1`. |

**5. Start the bot** from the `nora` folder, and leave the terminal open.

macOS or Linux:

```bash
.venv/bin/python bot.py
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe bot.py
```

**6. Save a reel.** When the terminal prints `Slash commands synced.`, run `/save` in your Discord server with the link of a reel in which someone speaks. NORA replies with `Saved note:` and the path of the new file. The first save takes longer, because it downloads the speech model. If you see an error, look it up in [Troubleshooting](docs/troubleshooting.md).

Notes are written only on the computer that runs `bot.py`. Other people in the server can use the commands too, and they see NORA's replies, which contain the full path of each note.

## Documentation

- [Setup](docs/setup.md): install NORA, save your first reel, and use `/save` and `/saveall`
- [How it works](docs/how-it-works.md): what happens to a reel at each step, and when NORA stops
- [Vault output](docs/vault-output.md): a complete example note, the files, and the tags
- [Configuration](docs/configuration.md): every setting with its default
- [Stack and costs](docs/stack-and-costs.md): what a save costs, what leaves your computer, and the limits
- [Troubleshooting](docs/troubleshooting.md): what each error means and how to fix it
- [Architecture](docs/architecture.md) and [Extending](docs/extending.md): for changing the code

Found a bug or have an idea? Open an [issue](https://github.com/dariodaddamio/nora/issues). To send a change, read [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md). NORA is under the [MIT license](LICENSE).
