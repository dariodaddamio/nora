# NORA - Notes for Obsidian from References via AI

NORA is a Discord bot that you run on your own computer: you give it an Instagram reel, and it writes a summarized, tagged note with the full transcript into your Obsidian vault.

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Discord](https://img.shields.io/badge/chat-Discord-5865F2.svg)](https://discord.com/developers/applications)
[![Obsidian](https://img.shields.io/badge/notes-Obsidian-7C3AED.svg)](https://obsidian.md/)

## Why

Instagram's saved collections are hard to search, so I started sharing reels to channels in my Discord server to find them again later. I rarely did. A Photoshop tutorial, a movie recommendation and a recipe all look the same as a list of links.

NORA reads that list for you. It downloads each reel, transcribes the speech on your computer, reads the text on screen, and asks a language model for a summary. What lands in the vault is a Markdown file you can search by what was said, with tags from one fixed list so that related notes share the same words.

## Quick start

You need [Python 3.11 or newer](https://www.python.org/downloads/), [ffmpeg](https://ffmpeg.org/), an existing Obsidian vault, and a Discord server where you can add a bot. [Tesseract](https://github.com/tesseract-ocr/tesseract) is optional and lets NORA read on-screen text.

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

Then set three values in `.env`:

| Setting | Value |
| --- | --- |
| `DISCORD_TOKEN` | The token of your Discord bot. [Setup](docs/setup.md#create-the-discord-bot) shows how to create one. |
| `OBSIDIAN_VAULT_PATH` | The full path of your vault folder, outside the `nora` folder |
| `OPENROUTER_API_KEY` | A key from [OpenRouter](https://openrouter.ai/keys), or empty to use [Ollama](https://ollama.com/) on your computer |

Start the bot from the `nora` folder, with the virtual environment active:

```bash
python bot.py
```

When the terminal prints `Slash commands synced.`, run `/save` in your Discord server and paste the link of a reel. NORA replies with `Saved note:` and the path of the new file. The first save takes longer, because it downloads the speech model.

Notes are written only on the computer that runs `bot.py`. Other people in the server can use the commands, but they see only NORA's replies.

## Documentation

- [Setup](docs/setup.md): install NORA, save your first reel, and use `/save` and `/saveall`
- [How it works](docs/how-it-works.md): what happens to a reel at each step, and when NORA stops
- [Vault output](docs/vault-output.md): a complete example note, the files, and the tags
- [Configuration](docs/configuration.md): every setting with its default
- [Models, costs and privacy](docs/stack-and-costs.md): what a save costs, what leaves your computer, and the limits
- [Troubleshooting](docs/troubleshooting.md): what each error means and how to fix it
- [Architecture](docs/architecture.md) and [Extending](docs/extending.md): for changing the code

Found a bug or have an idea? Open an [issue](https://github.com/dariodaddamio/nora/issues). To send a change, read [CONTRIBUTING.md](CONTRIBUTING.md) and the [code of conduct](CODE_OF_CONDUCT.md). NORA is under the [MIT license](LICENSE).
