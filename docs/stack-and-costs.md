# Models, costs and privacy

Back to main [README](../README.md) · [All docs](README.md)

This page covers what a save costs, what leaves your computer, and what NORA cannot do. After it you can choose between a free, a paid and a local model.

NORA itself is free, and most of its work happens on your computer. Only the language model can cost money.

## Choose a model

| Choice | Set in `.env` | What you pay | Who sees the text |
| --- | --- | --- | --- |
| Free models on OpenRouter | `OPENROUTER_API_KEY`, and `OPENROUTER_MODEL=openrouter/free`, the default | Nothing, within OpenRouter's limits for free models | OpenRouter and the provider it picks |
| A model of your choice on OpenRouter | `OPENROUTER_API_KEY`, and its id in `OPENROUTER_MODEL` | That model's price for each token | OpenRouter and the model's provider |
| Ollama | `OPENROUTER_API_KEY` empty, and `OLLAMA_MODEL` | Nothing, but the model needs memory and time on your computer | Nobody else |

`openrouter/free` is a good start, because you can see complete notes before you decide to pay. If the summaries are vague, or many notes have `tag_review: True`, choose a stronger model before you change other settings: tags, summary, check and title all come from it.

NORA never switches between the two by itself. If OpenRouter fails while a key is set, the save fails too, even when Ollama is running.

## Calls for each save

| What | Calls to the model |
| --- | --- |
| A normal save with the default settings | 5 |
| `PIPELINE_MODE=basic` | 1 |
| `TITLE_STYLE` other than `clean` | 1 fewer |
| `VISION_CONTEXT_ENABLED=true` | 1 more, with up to three pictures |
| `REWRITE_CONTRADICTED_CLAIMS=true`, when a claim is contradicted | 2 more |
| Answers from the model that are not valid JSON | Up to 5 more |
| A link that is already saved, or a reel that the transcript check stops | 0, or 1 if `VISION_CONTEXT_ENABLED` is on and the check stops the reel |

Four of the five calls contain the transcript, and each may include up to about 18,000 characters of it. From a longer transcript, NORA sends the first 15,000 characters and the last 2,500. The note always keeps the full text.

OpenRouter limits how many requests to free models it accepts per minute and per day, and a `/saveall` with 50 new reels makes about 250. Its [limits page](https://openrouter.ai/docs/api-reference/limits) has the current numbers. When you reach the limit, saves fail with `OpenRouter error 429`. Run `/saveall` again later, and it continues with the reels that are missing.

## What leaves your computer

| Goes to | What | When |
| --- | --- | --- |
| Instagram | The request for the reel, with your login cookies if you set them | Every new save |
| Discord | Your commands and NORA's replies, which contain the full path of the note on your computer | Every command |
| OpenRouter | The transcript, the caption, the text on screen, and the summary for checking and naming | Every new save while `OPENROUTER_API_KEY` is set |
| OpenRouter | Up to three frames as pictures | Only with `VISION_CONTEXT_ENABLED=true` |
| Hugging Face | A request for the Whisper speech model | The first time NORA transcribes. Later it uses the copy on your computer, but may contact Hugging Face to look for that copy's version. |

The audio, the video and your existing notes stay on your computer. NORA does not add the link of the reel or your Discord name to what it sends to the model. The code has no analytics and reports nothing to the author.

Some providers of free models may keep or train on what they receive. You decide in your [OpenRouter privacy settings](https://openrouter.ai/settings/privacy) whether your requests may go to them. With Ollama, the text never leaves your computer.

NORA can read messages in the channels that it can see, because `/saveall` needs that. It reads them only while `/saveall` runs, and it uses only the Instagram links in them.

## What stays on disk

| File or folder | What it holds | Can you delete it? |
| --- | --- | --- |
| `.env` | Your token, your key and your settings | No, NORA needs it |
| `processed.json` | The links you saved and the paths of their notes | Yes, but every link then counts as new |
| `eta-history.json` | How long each step took | Yes |
| `temp/` | Videos, audio and frames of saves that failed or were stopped | Yes, when no save is running |
| `vocabulary.json` | Your own tag list, if you made one | Yes, NORA then uses the list it came with |

Git ignores all of them. Notes contain the full transcript and frames of other people's reels, so think about their rights before you publish a vault.

## Limits

- **Only Instagram, and only video with speech.** NORA refuses other links. A reel with only music, or without sound, fails even if its caption is good.
- **Only text in the Latin alphabet.** Whisper understands other scripts, but the transcript check counts only words made of the letters a to z and digits, so NORA stops at a reel in Japanese or Arabic unless its caption has six words in Latin letters. With **Try anyway** it still becomes a note.
- **On-screen text only in English.** Tesseract always runs with its English data. Decorative fonts, small text and fast cuts often come out as nonsense or as nothing.
- **No understanding of the picture.** Unless `VISION_CONTEXT_ENABLED` is on, the model never learns what a reel shows, only what is said and written in it.
- **The check has limits too.** `## Verification` is the opinion of the same model that wrote the summary, and it looks at the key ideas only, 12 at most.
- **Slow saves lose their reply.** Discord accepts updates to a reply for 15 minutes. If a save takes longer, the note is still written, but Discord does not tell you.
- **No sync and no hosting.** NORA writes to one folder on one computer.
