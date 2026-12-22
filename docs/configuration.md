# Configuration

Back to main [README](../README.md)

You need only [three settings](#required) to start. The others change how strict NORA is, how much of a reel it reads, and how it names notes.

Settings live in `.env` in the `nora` folder. NORA reads the file when it starts, so restart `bot.py` after a change. The one exception is the tag list, `vocabulary.json`, which is read again for each save.

For settings that are on or off, write `true`, `yes`, `y` or `1` for on. Any other value, including `on`, counts as off. A word where a number belongs causes an error: at startup for the settings under [Discord updates](#discord-updates), [`/saveall`](#saveall) and [`/save`](#the-save-command), and at the next save for the rest.

## Required

| Setting | What it is | If it is missing |
| --- | --- | --- |
| `DISCORD_TOKEN` | The token of your Discord bot | `bot.py` stops with `KeyError: 'DISCORD_TOKEN'`. |
| `OBSIDIAN_VAULT_PATH` | The full path of an existing vault folder, outside the `nora` folder | Each save stops with a message that names the problem. |
| `OPENROUTER_API_KEY` | Your OpenRouter key | NORA uses Ollama. |

## Model

| Setting | Default | What it does |
| --- | --- | --- |
| `OPENROUTER_MODEL` | `openrouter/free` | The model to use when `OPENROUTER_API_KEY` is set: any model id from OpenRouter |
| `OLLAMA_MODEL` | `llama3.1` | The model to use without a key. NORA adds `:latest` if you give no version. |
| `PIPELINE_MODE` | `graph` | `graph` writes the full note. Any other value, such as `basic`, makes one call to the model for the text and writes a note without fields, tags or frames. `VISION_CONTEXT_ENABLED` adds its call in this mode too. |

NORA reaches Ollama at `http://localhost:11434`. This address is fixed in the code.

## Tags and entities

| Setting | Default | What it does |
| --- | --- | --- |
| `VOCABULARY_PATH` | Empty | A different tag list. When empty, NORA uses `vocabulary.json` if it exists, and otherwise `vocabulary.example.json`. A wrong path stops each save after the transcription. |
| `GRAPH_MIN_ENTITY_CONFIDENCE` | `0.55` | The least confidence an entity needs to be listed. Lower it for more entities and more noise. |
| `MAX_TOPICS_PER_VIDEO` | `6` | How many `subtopics` a note keeps. It does not change the tags. |
| `accept_confidence`, in the vocabulary file under `rules` | `0.6` | The least confidence a tag needs. Raise it for fewer tags and more notes marked for review. |

[Vault output](vault-output.md#tags) explains the tag list itself.

## Text on screen

NORA reads the text in the frames with Tesseract, by optical character recognition (OCR).

| Setting | Default | What it does |
| --- | --- | --- |
| `VISUAL_CONTEXT_ENABLED` | `true` | Takes frames and reads their text. When off, notes have no frames, and the model gets no on-screen text. |
| `MAX_KEYFRAMES_ANALYZED` | `12` | How many frames NORA reads. The model gets the text of the first 12 only, so with a higher number it does not learn what the end of the reel shows. A higher number only gives NORA more frames to choose the pictures in the note from. |
| `MAX_IMAGES_PER_NOTE` | `3` | How many frames go into the note, from 1 to 3 |
| `FRAME_SAMPLING_MODE` | `interval` | `interval` spreads the frames over the reel. `scene` takes the frames after the first visible cuts, which suits a reel with a few clear cuts, and uses `interval` if it finds none. |
| `FRAME_INTERVAL_SECONDS` | `2` | The longest gap between frames that NORA considers in `interval` mode. It then keeps an even selection of `MAX_KEYFRAMES_ANALYZED` frames, so changing the interval has little effect. |
| `OCR_TESSERACT_CMD` | `tesseract` | The Tesseract command, or its full path |
| `VISION_CONTEXT_ENABLED` | `false` | Also sends the chosen frames to a model that can see them. It works only with OpenRouter and adds one call, even if the save then stops at the transcript check. |
| `OPENROUTER_VISION_MODEL` | Empty | The model for those frames. When empty, NORA uses `OPENROUTER_MODEL`. |
| `FFMPEG_PATH` and `FFPROBE_PATH` | `ffmpeg` and `ffprobe` | Full paths, for when the terminal that runs NORA cannot find them, or finds ffmpeg 9 |

## Transcript check

NORA checks the transcript before it writes a note. [How it works](how-it-works.md#6-check-the-transcript) explains the reasons.

| Setting | Default | What it does |
| --- | --- | --- |
| `TRANSCRIPT_GATE_ENABLED` | `true` | Turns the whole check on or off, including the comparison with the caption |
| `TRANSCRIPT_MIN_WORDS` | `20` | The fewest words a transcript may have |
| `TRANSCRIPT_MIN_UNIQUE_WORDS` | `12` | The fewest different words |
| `TRANSCRIPT_MIN_ALPHA_RATIO` | `0.55` | The least share of its characters that are letters |
| `CAPTION_CONTEXT_ENABLED` | `true` | Uses the caption. When off, NORA neither compares it nor sends it to the model. |
| `CAPTION_MISMATCH_GATE_ENABLED` | `true` | Stops when the speech and the caption share too few words |
| `TRANSCRIPT_CAPTION_MIN_OVERLAP` | `0.08` | The least share of the caption's keywords that has to appear in the transcript. Lower it if NORA often stops on reels with long captions. |
| `CAPTION_PRIMARY_WHEN_TRANSCRIPT_WEAK` | `true` | Lets a good caption stand in for a weak transcript |
| `CAPTION_MIN_WORDS` | `6` | How many words a caption needs for that |
| `TRANSCRIPT_GATE_ALLOW_FORCE` | `true` | Lets **Try anyway** skip the check. When off, the button still appears but fails. |

## Checking the summary

| Setting | Default | What it does |
| --- | --- | --- |
| `CONSISTENCY_CHECK_ENABLED` | `true` | Has the model compare the key ideas with the transcript, in one extra call. When off, NORA still does it for reels whose words on screen and speech differ a lot. |
| `REWRITE_CONTRADICTED_CLAIMS` | `false` | Rewrites a summary that has contradicted claims and checks it again, in two more calls |
| `MIN_ALIGNMENT_SCORE_FOR_STRICT_MODE` | `0.25` | Below this `alignment_score`, the model is told to mark uncertainty. Raise it for more careful notes. |

## Titles and file names

| Setting | Default | What it does |
| --- | --- | --- |
| `TITLE_STYLE` | `clean` | Where the title comes from, see below |
| `NOTE_FILENAME_STYLE` | `human` | `human` keeps spaces and capitals. `slug` gives `sourdough-starter-feeding-schedule.md`. |
| `ALLOW_FILENAME_DATE_PREFIX` | `false` | Puts the date first: `2026-12-22 - Sourdough Starter Feeding Schedule.md` |

| `TITLE_STYLE` | The title is |
| --- | --- |
| `clean` | Written by the model, in one extra call |
| `heuristic` | The first specific subtopic, or else the most frequent words of the transcript. `fallback`, `keywords` and `messy` mean the same. |
| `summary_heading` | The heading of the summary, or the `heuristic` title if that is generic. `summary` means the same. |
| `category` | The domain of the note |

NORA prints a warning in the terminal for any other value and uses `heuristic`.

## Instagram login

| Setting | Default | What it does |
| --- | --- | --- |
| `YTDLP_COOKIES_FROM_BROWSER` | Empty | Takes your Instagram login from a browser on this computer, such as `firefox` |
| `YTDLP_COOKIES_FILE` | Empty | Takes it from an exported cookies file in Netscape format |

Set one of them when Instagram refuses a download. Whoever has a cookies file can use your Instagram account, so treat it like a password. Git ignores a file named `cookies.txt` in the `nora` folder.

## The `/save` command

| Setting | Default | What it does |
| --- | --- | --- |
| `SAVE_MAX_CONCURRENT` | `2` | How many reels are processed at the same time, including those of `/saveall`. With `1`, two saves can never [overwrite each other's entry](troubleshooting.md#a-reel-was-saved-twice) in `processed.json`. |

## `/saveall`

| Setting | Default | What it does |
| --- | --- | --- |
| `SAVEALL_DEFAULT_MAX_MESSAGES` | `500` | Messages to read when you give no `max_messages` |
| `SAVEALL_HARD_MAX_MESSAGES` | `5000` | The highest `max_messages` that is accepted. A higher request is lowered to it. |
| `SAVEALL_DEFAULT_MAX_NEW_LINKS` | `50` | New notes to write when you give no `max_new_links` |
| `SAVEALL_HARD_MAX_NEW_LINKS` | `200` | The highest `max_new_links` that is accepted |
| `SAVEALL_PROGRESS_EVERY` | `10` | How many saved notes pass between two updates in Discord |
| `SAVEALL_EDIT_ORIGINAL_PROGRESS` | `true` | Updates one reply in place. When off, each update is a new message. |
| `SAVEALL_FALLBACK_CHANNEL_MESSAGE` | `false` | Tries to post the final count as a normal message if Discord no longer accepts the reply. The bot needs permission to write in the channel. |

## Discord updates

| Setting | Default | What it does |
| --- | --- | --- |
| `DISCORD_ETA_UPDATE_INTERVAL_SECONDS` | `10` | Seconds between two updates of the `/save` message, at least 3 |

## Time estimates

| Setting | Default | What it does |
| --- | --- | --- |
| `ETA_BASE_SECONDS` | `8.0` | Fixed part of the first estimates |
| `ETA_PER_VIDEO_SECOND` | `0.75` | Seconds added for each second of video |
| `ETA_LLM_OVERHEAD_SECONDS` | `10.0` | Seconds added for the model |
| `ETA_HISTORY_PATH` | `eta-history.json` | Where NORA records how long steps took, for later estimates. [`eta-history.example.json`](../eta-history.example.json) shows how an empty one looks. You can delete the file to start again. |
| `ETA_MIN_SAMPLES` | `3` | Records a step needs before they replace the fixed estimate |
| `ETA_HISTORY_WINDOW` | `200` | Records kept for each step, at least 20 |
| `ETA_QUANTILE` | `0.75` | How careful the estimate is, from 0.5, the middle of the earlier times, to 0.99, close to the slowest |

## Working files and logs

| Setting | Default | What it does |
| --- | --- | --- |
| `KEEP_TEMP` | `false` | Keeps the video, audio and frames under `temp/` after every save |
| `KEEP_TEMP_ON_FAILURE` | `true` | Keeps them after a save that failed or was stopped by the transcript check |
| `SUBPROCESS_VERBOSE_LOGS` | `false` | Shows the full output of `yt-dlp` and `ffmpeg` in the terminal. NORA then cannot read their errors, so its messages in Discord are less specific. |
| `EMOJI_LOGS_ENABLED` | `true` | Emoji in the terminal log |

The template with all of these is [`.env.example`](../.env.example).
