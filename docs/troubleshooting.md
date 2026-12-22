# Troubleshooting

Back to main [README](../README.md)

Start with the message you see in Discord or in the terminal. The sections follow the order in which you would meet the problems.

The terminal that runs `bot.py` shows which step went wrong. Downloads, `ffmpeg` and calls to the model print `START` and then `DONE` or `FAIL`, so look for the first `FAIL`. After any change to `.env`, restart the bot.

## The bot does not start

| The terminal shows | Cause | Fix |
| --- | --- | --- |
| `KeyError: 'DISCORD_TOKEN'` | There is no token. | Put it in `.env`, in the same folder as `bot.py`. |
| `LoginFailure: Improper token has been passed.` | The token is wrong, or still the example from `.env.example`. | Use **Reset Token** on the **Bot** page and copy the new token into `.env`. |
| `PrivilegedIntentsRequired` | **Message Content Intent** is off. | Turn it on, on the **Bot** page of the [Discord Developer Portal](https://discord.com/developers/applications). |
| `No matching distribution found for av==18.0.0`, during the install | Python is older than 3.11. | [Install Python 3.13](setup.md#install-the-programs), delete the `.venv` folder, and repeat the commands in [Install](setup.md#install) from the one that makes `.venv`. |
| `No matching distribution found for onnxruntime`, during the install | Python is 3.15 or newer. | The same fix |
| `ModuleNotFoundError` | The bot was started with another Python than the one in `.venv`, or its packages are not installed. | Use the commands in [Install](setup.md#install) and [Start the bot](setup.md#start-the-bot). |

## The commands do not appear

Check that the terminal printed `Slash commands synced.` If it did, try reloading Discord. If they are still missing, check that you invited the bot with the scope `applications.commands`, and invite it again with [both scopes](setup.md#create-the-discord-bot) if you did not.

## A save fails

Discord shows `Failed to process link:` and one of these messages.

| Message | Cause and fix |
| --- | --- |
| `Set OBSIDIAN_VAULT_PATH to an existing Obsidian vault folder to save notes.` | The setting is empty. Put the full path of your vault in `.env`. |
| `OBSIDIAN_VAULT_PATH folder does not exist` | The path is wrong, or still the example from `.env.example`. The message shows the path that NORA looked for. |
| `OBSIDIAN_VAULT_PATH points inside the NORA repo` | Choose a vault outside the `nora` folder. |
| `Instagram blocked the download (login/session).` | See [Instagram refuses the download](#instagram-refuses-the-download). |
| `ffmpeg was not found on PATH for the bot process.` | [Install ffmpeg](setup.md#install-the-programs) and open a new terminal. If `ffmpeg -version` works but NORA still does not find it, set `FFMPEG_PATH` and `FFPROBE_PATH` to the full paths. |
| `Download or media step failed.` | Read the end of the message and the terminal. `Output file does not contain any stream` means that the reel has no sound, and NORA cannot use it. |
| `Transcript was empty.` | Whisper returned no text, as can happen with music or very quiet speech. NORA cannot use this reel. |
| A message with `localhost` and `11434` | NORA is using Ollama, and Ollama is not running. Start it, or set `OPENROUTER_API_KEY`. |
| `Ollama error` with a number | Ollama is running but refused the request. Check with `ollama list` that the model in `OLLAMA_MODEL` is installed. |
| `OpenRouter error 401` | OpenRouter does not accept the key. Copy it again from its [Keys page](https://openrouter.ai/keys). |
| `OpenRouter error 429` | OpenRouter or the model's provider takes no more requests for now. The text after the number gives the reason, such as a [limit for free models](stack-and-costs.md#calls-for-each-save). Wait, or choose another model. |
| `VOCABULARY_PATH does not exist` | Correct the path, or leave it empty to use the tag list that comes with NORA. |

`No transcript detected` with a **Try anyway** button is not a failure. The transcript check stopped the save, and NORA [asks you what to do](how-it-works.md#when-nora-stops-and-asks).

## Instagram refuses the download

First update `yt-dlp`, the program that NORA downloads with, and check that it runs. Do this in the `nora` folder, with the Python that runs the bot.

macOS or Linux:

```bash
.venv/bin/python -m pip install -U yt-dlp
.venv/bin/python -m yt_dlp --version
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\python.exe -m pip install -U yt-dlp
.\.venv\Scripts\python.exe -m yt_dlp --version
```

If that does not help, the reel may need a login. NORA can use yours in two ways:

- **From a browser:** log in to Instagram in Firefox and set `YTDLP_COOKIES_FROM_BROWSER=firefox`.
- **From a file:** export your Instagram cookies in Netscape format and set `YTDLP_COOKIES_FILE` to the file. The [yt-dlp FAQ](https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp) shows how. Never commit or share this file.

NORA also shows the login message for some other errors that mention Instagram, such as a network that blocks the site. If cookies do not help, read the `stderr tail` in the terminal.

Two messages are about browser cookies on Windows:

| Message | Fix |
| --- | --- |
| `Could not read the browser cookie database.` | Quit the browser completely, end `msedge.exe` or `chrome.exe` in Task Manager if it is still there, and save again. |
| `Instagram cookies could not be decrypted (Chrome DPAPI).` | `yt-dlp` could not decrypt Chrome's cookies. Remove `YTDLP_COOKIES_FROM_BROWSER=chrome` and set `YTDLP_COOKIES_FILE` instead. |

## A save seems stuck

NORA tries to update the Discord message every 10 seconds, but its numbers can stay the same during a long step. Transcription can take minutes on a slow computer, and the first save also downloads the speech model. `still working (past estimate)` means that the estimate was too low, and nothing else. If the model does not answer, NORA gives up on that request after two minutes with OpenRouter and after ten minutes with Ollama.

If you see only Discord's "thinking" state, NORA is looking up the reel, or yours is waiting because two other saves are running.

Discord stops accepting updates to a reply after 15 minutes, so it cannot show the result of a longer save. The terminal does:

| The terminal shows for this save | What it means |
| --- | --- |
| `RUN done` with `status=success` | The note is in the vault, and the link is in `processed.json`. |
| `RUN done` with `status=failed` | There is no note. The first `FAIL` above it, or a line that starts with `transcript gate:`, shows why. Run `/save` again to get the message, or the **Try anyway** button, in Discord. |
| `RUN start` without a `RUN done` | The save is still running. |
| No `RUN start` | The save waited more than 15 minutes for its turn and never began. Run `/save` again. |

## The note is not in the vault

The reply contains the full path, so compare it with the vault that is open in Obsidian. If you changed `OBSIDIAN_VAULT_PATH`, `/save` still returns the note in the old vault for as long as that file exists. The setting has to be the vault folder and not a folder inside it. Notes are always on the computer that runs the bot, not on that of the person who typed the command.

If you deleted a note and want it back, use `/save`. `/saveall` skips every link in `processed.json`, even if its note is gone.

## A reel was saved twice

There are three ways this can happen:

- The links differ, for example in the part after `?`. NORA treats them as two reels.
- You started the bot from another folder, so it used another `processed.json`.
- Two saves ran at the same time. Each one writes the whole list when it finishes, so the later one can remove the entry of the earlier one. Set `SAVE_MAX_CONCURRENT=1` to rule this out.

## `/saveall` misses links

| What you notice | Cause |
| --- | --- |
| Only old links are saved | `/saveall` starts at the oldest message. Set `oldest_first` to `False`, or raise `max_messages`. |
| Links posted by another bot are ignored | NORA skips messages from bots. |
| The skipped count is higher than expected | It includes reels that failed the transcript check. Use `/save` on them to get **Try anyway**. |
| The final count never appears, and the terminal shows `401` or `50027` | The run took longer than the 15 minutes that Discord allows. The count is in the terminal under `[SAVEALL] SUMMARY`, and each reel with `status=success` above it has its note. With `SAVEALL_FALLBACK_CHANNEL_MESSAGE=true`, NORA tries to post the count in the channel, if it has permission to write there. |

## The note is poor

| What is wrong | What to change |
| --- | --- |
| The summary misses what was on screen | Look for `OCR` lines under `## Visual Highlights`. If there are none, check that `tesseract --version` works, or set `OCR_TESSERACT_CMD`. If the text is nonsense, set `VISION_CONTEXT_ENABLED=true` with a model on OpenRouter that accepts images. For a reel with a few clear cuts, try `FRAME_SAMPLING_MODE=scene`. |
| There is no `## Visual Highlights` | Look in the terminal for `FAIL extract keyframes`. If `Unrecognized option 'vsync'` follows it, you have ffmpeg 9: [install version 8](setup.md#install-the-programs), or set `FFMPEG_PATH` to it. If there is no `FAIL`, check that `VISUAL_CONTEXT_ENABLED` is on and `PIPELINE_MODE` is `graph`. |
| The summary claims things that were not said | Set `REWRITE_CONTRADICTED_CLAIMS=true`, raise `MIN_ALIGNMENT_SCORE_FOR_STRICT_MODE` to `0.35`, or use a stronger model. |
| The summary is too careful | Lower `MIN_ALIGNMENT_SCORE_FOR_STRICT_MODE` to `0.15`. |
| Many notes have `tag_review: True` | Add [terms or aliases](vault-output.md#change-the-vocabulary) for the subjects you save, or use a stronger model. |
| Few entities are listed | Lower `GRAPH_MIN_ENTITY_CONFIDENCE` to `0.40`. |
| NORA stops at reels that are fine | Lower `TRANSCRIPT_CAPTION_MIN_OVERLAP` if the reason is the caption, or `TRANSCRIPT_MIN_WORDS` if the reels are short. |

A saved reel is not processed again when you change a setting. To make a new version, move the note out of the vault, or delete it if you need nothing from it, and run `/save` with the same link.

## The `temp` folder keeps growing

NORA keeps the working files of each save that failed or was stopped, including the video. Delete the folder while no save is running, or set `KEEP_TEMP_ON_FAILURE=false`. If successful saves stay there too, `KEEP_TEMP` is on.

## Still stuck?

Open an [issue](https://github.com/dariodaddamio/nora/issues) with the error and the few lines of the terminal that show the step that failed. Issues are public and the log can contain more than you expect, so read those lines first and remove:

- your Discord token, your OpenRouter key, and anything from a cookies file
- paths with your user name, and the names of your notes
- links to reels, and text from a reel or its caption
- the numbers after `guild_id` and `channel_id`, which identify your server and channel
