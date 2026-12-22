# Stack and costs

Back to main [README](../README.md) · [All docs](README.md)

NORA itself is free, and most of its work happens on your computer: `yt-dlp` downloads the reel, ffmpeg takes out the sound and the frames, Tesseract reads the text on screen, and Whisper transcribes the speech. Only the language model can cost money, and it is also the part that can send the text of a reel to another company.

## Choose a model

| Choice | Set in `.env` | What you pay | Who sees the text |
| --- | --- | --- | --- |
| Free models on OpenRouter | `OPENROUTER_API_KEY`, and `OPENROUTER_MODEL=openrouter/free`, the default | Nothing, within OpenRouter's limits for free models | OpenRouter and the provider it picks |
| A model of your choice on OpenRouter | `OPENROUTER_API_KEY`, and its id in `OPENROUTER_MODEL` | That model's price for each token | OpenRouter and the model's provider |
| Ollama | `OPENROUTER_API_KEY` empty, and `OLLAMA_MODEL` | Nothing, but the model needs memory and time on your computer | Ollama, on your computer |

`openrouter/free` is a good start, because you can see complete notes before you decide to pay. If the summaries are vague, or many notes have `tag_review: True`, choose a stronger model before you change other settings: tags, summary, check and title all come from it.

NORA never switches between the two by itself. While a key is set it uses OpenRouter, even if OpenRouter fails and Ollama is running. A failed request for the summary stops the save, while some others can fail and you still get a note. [How it works](how-it-works.md#7-write-the-summary) says which.

## Calls for each save

| What | Calls to the model |
| --- | --- |
| A save with the default settings, when the summary lists key ideas and no call has to be repeated | 5 |
| `PIPELINE_MODE=basic` | 1 in place of the 5 |
| `VISION_CONTEXT_ENABLED=true` with an OpenRouter key, also in `basic` mode | 1 more, with up to three pictures |
| `TITLE_STYLE` other than `clean` | 1 fewer |
| `REWRITE_CONTRADICTED_CLAIMS=true`, when a claim is contradicted | 2 more |
| Calls that fail, or answers that are not valid JSON | Up to 5 more |
| A link that is already saved | 0 |
| A reel without usable speech | 0, or the 1 with pictures if `VISION_CONTEXT_ENABLED` is on |

The call with pictures goes out before NORA transcribes the speech, so you can pay for it and get no note. It uses the model in `OPENROUTER_VISION_MODEL` if you set one, so check the price of that model too.

Four of the five calls contain the transcript, and each may include up to about 18,000 characters of it. From a longer transcript, NORA sends the first 15,000 characters and the last 2,500. The note always keeps the full text.

A `/saveall` that writes 50 notes makes about 250 calls, and more when some have to be repeated. `max_new_links` limits the notes and not the calls, because a reel that fails can have used some too.

OpenRouter limits how many requests to free models it accepts, and its [limits page](https://openrouter.ai/docs/api-reference/limits) has the current numbers. If a save fails with `OpenRouter error 429`, read the text after the number, because the model's provider can also be the one that is busy. Wait or choose another model, and then run `/saveall` again to retry the reels that were not saved.

## What leaves your computer

| Goes to | What | When |
| --- | --- | --- |
| Instagram | A request for the reel's length and caption, with your login cookies if you set them | Every `/save`, even for a link that you saved before, and every new link in a `/saveall` |
| Instagram | The download of the reel, with the same cookies | Every new save |
| Discord | Your commands and NORA's replies. A reply can contain the full path of a note on your computer, or the text of an error. | Every command |
| OpenRouter | The transcript, the caption, the text on screen, and the summary for checking and naming | Every new save while `OPENROUTER_API_KEY` is set |
| OpenRouter | Up to three frames as pictures | With `VISION_CONTEXT_ENABLED=true` and a key, even if the save then stops |
| Hugging Face | A request for the Whisper speech model | The first time NORA transcribes. Later it uses the copy on your computer, but may contact Hugging Face to look for that copy's version. |

The audio, the video and your existing notes stay on your computer. NORA does not add the link of the reel or your Discord name to what it sends to the model. The caption, the transcript and the on-screen text go out as they are, though, with any names, account names or links in them. The code has no analytics and reports nothing to the author.

Some providers of free models may keep or train on what they receive. You decide in your [OpenRouter privacy settings](https://openrouter.ai/settings/privacy) whether your requests may go to them.

With Ollama, NORA sends the same text to the Ollama server on this computer. Instagram and Discord still receive what the table shows.

### Your Discord messages

NORA asks Discord for the content of messages as soon as it connects, because `/saveall` needs it. While the bot runs, Discord therefore also sends it the new messages in the channels that it can see. NORA has no code that uses or saves those. When someone runs `/saveall`, NORA reads the older messages of that one channel and takes only the Instagram links out of them. If the bot should not see a channel, take away its **View Channels** permission there.

## What stays on disk

| File or folder | What it holds | Can you delete it? |
| --- | --- | --- |
| `.env` | Your token, your key and your settings | No, NORA needs it |
| `processed.json` | The links you saved and the paths of their notes | Yes, but every link then counts as new |
| `eta-history.json` | How long the steps of earlier saves took | Yes |
| `temp/` | What a failed or stopped save had made by then, such as the video, the audio and the frames | Yes, when no save is running |
| `vocabulary.json` | Your own tag list, if you made one | Yes, NORA then uses the list it came with |

Git ignores all of them. Notes contain the full transcript and frames of other people's reels, so think about their rights before you publish a vault.

## Limits

- **Only Instagram, and only video in which Whisper finds words.** NORA refuses other links. A reel without a sound track, or for which Whisper returns no text, fails even if its caption is good.
- **Other alphabets can be stopped.** Whisper understands other scripts, but the transcript check counts only words made of the letters a to z and digits, so NORA can stop at a reel in Japanese or Arabic. With **Try anyway** it still becomes a note.
- **On-screen text only in English.** Tesseract always runs with its English data. Decorative fonts, small text and fast cuts often come out as nonsense or as nothing.
- **No understanding of the picture.** Unless `VISION_CONTEXT_ENABLED` is on, the model never learns what a reel shows, only what is said and written in it.
- **The check has limits too.** `## Verification` is the opinion of the same model that wrote the summary, and it looks at the key ideas only, 12 at most.
- **Slow saves lose their reply.** Discord accepts updates to a reply for 15 minutes. A longer save goes on and can succeed or fail, but only the terminal tells you. [A save seems stuck](troubleshooting.md#a-save-seems-stuck) shows what to look for.
- **No sync and no hosting.** NORA writes to one folder on one computer.
