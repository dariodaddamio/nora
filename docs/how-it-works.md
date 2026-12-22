# How it works

Back to main [README](../README.md) · [All docs](README.md)

A reel goes through eight steps on its way to a note. Some of them can fail without ending the save, and at step 6 NORA can stop and ask you what to do.

| Step | What does it | If it fails |
| --- | --- | --- |
| 1. Check the vault and the link | NORA | The save stops before the video is downloaded. |
| 2. Download the reel | `yt-dlp` | The save stops. |
| 3. Take the audio, and the frames | `ffmpeg` | Without audio the save stops. Without frames it goes on. |
| 4. Read the text on screen | Tesseract | The save goes on without on-screen text. |
| 5. Transcribe the speech | Whisper, on your computer | The save stops if there are no words at all. |
| 6. Check the transcript | NORA | NORA stops and shows **Try anyway**. |
| 7. Tag, summarize, verify and name the note | OpenRouter or Ollama | It depends on the call, see [below](#7-write-the-summary). |
| 8. Write the files | NORA | The save stops. |

```mermaid
flowchart TD
  A["/save or /saveall"] --> B{Saved before?}
  B -->|yes| C[Return the existing note]
  B -->|no| D[yt-dlp downloads the reel]
  D --> E[ffmpeg extracts audio]
  D --> F[ffmpeg takes frames, Tesseract reads them]
  E --> G[Whisper transcribes the speech]
  F --> G
  G --> H{Is the transcript usable?}
  H -->|yes, or the caption is| I[The model tags, summarizes, verifies and names]
  H -->|no| J[Try anyway button]
  J -->|you press it| D
  I --> K[Note and frames in the vault]
```

## The steps

### 1. Check the vault and the link

For `/save`, NORA first asks Instagram for the length and the caption of the reel, because it shows you an estimate. This happens even if you saved the link before. `/saveall` shows no estimate, so it checks its list of saved links first.

Before it downloads the video, NORA makes sure that `OBSIDIAN_VAULT_PATH` is a folder that exists outside the `nora` folder. Without that check a wrong path would show only after minutes of work. Then it looks for the link in `processed.json`, its list of saved links. If the link is there and the file still exists, NORA returns that note without a download or a call to the model. It does so even if the file is in another vault than the one you have set now.

If you moved the vault, the path in the list no longer exists. On `/save`, NORA then looks for the same file name in the `Instagram Notes` folder of the current vault, and corrects the list when it finds the file. If you deleted the note, `/save` makes a new one. `/saveall` does not, because it skips every link in the list without looking for the file.

### 2. Download the reel

NORA uses `yt-dlp` to look up the length and the caption, and then again to download the video into a folder of its own under `temp/`. It keeps a successful lookup for 90 seconds, so the estimate and the save normally share one. Lookup and download both use your Instagram cookies if you set them, because Instagram shows some reels only to a logged-in account.

If the lookup fails, the estimate shows a video length of `0s`. NORA repeats the lookup up to two times and then tries the download in any case. If the lookup never works, NORA has no caption to work with. If the download fails, the save stops, and the message tells you what to set.

### 3. Take the audio and the frames

`ffmpeg` writes the sound as a mono file at 16 kHz while it also takes still frames from the video. By default NORA keeps at most 12 frames, spread over the whole reel, so that the last seconds count as much as the first ones. With `FRAME_SAMPLING_MODE=scene` it takes the frames after the first visible cuts instead. A reel without an audio track stops here.

### 4. Read the text on screen

Tesseract reads the text in each frame, in English. This is called optical character recognition, and notes label the result `OCR`. NORA gives the model up to 240 characters for each of the first 12 frames, together with a time in the reel. That time is an estimate from the order of the frames. For the note, it picks up to three frames with the most distinct words, and keeps them apart in time so that you do not get the same shot three times.

The model gets the words, not the pictures. If you set `VISION_CONTEXT_ENABLED=true` and use OpenRouter, NORA also sends the chosen frames to a model that can see them, and adds its description to the on-screen text. This call happens before the transcript check, so you can pay for it even when the save then stops.

### 5. Transcribe the speech

The Whisper model `base` runs on your processor and turns the audio into text, in the language that it hears. The audio itself never leaves your computer. This is often the longest step, and the numbers in Discord can stand still until it ends.

If Whisper returns no text at all, the save fails with `Transcript was empty.`, even if the caption is good. There is no **Try anyway** button in this case. A reel with only music can end this way, but Whisper can also return lyrics or a few stray words, and then the next step decides.

### 6. Check the transcript

A summary of a bad transcript looks as convincing as a summary of a good one, so NORA checks the text before the model sees it. It asks two questions:

1. **Is there enough speech?** The transcript needs at least 20 words and 12 different words, and letters have to make up at least 55% of its characters. It also fails when more than 65% of its words are repeats, or when it contains at least two signs of music or filler, such as "music" and "la la".
2. **Does it match the caption?** If the caption has keywords, at least 8% of them have to appear in the transcript. A lower share can mean that Whisper heard the lyrics of a song and not the person in the reel.

A weak transcript can still become a note if the caption has six words or more. NORA then tells the model to use the caption as the main source, and the note says so under `## Context Source`. With `VISION_CONTEXT_ENABLED=true`, a shorter caption is enough if the description of the frames matches it, and such a match also settles the second question. In every other case, a failed check stops the save.

For the word counts, in the transcript and in the caption, NORA sees only words made of the letters a to z, digits and apostrophes. It can therefore stop at a good transcript in Japanese or Arabic.

### 7. Write the summary

With the default settings NORA normally makes five calls to the model, one after another:

| Call | What it returns | If the answer is unusable |
| --- | --- | --- |
| `classify` | Tags from the [vocabulary](vault-output.md#tags), each with a confidence, and short subtopics | NORA asks again and then asks for a repair. If the repair is unusable too, the note is saved without a topic and marked for review. |
| `entities` | The people, tools, brands and ideas that are named | The same two retries, and then a note without entities |
| `summary` | The text of the note | The save stops if the call fails. |
| `verify` | For each key idea, whether the transcript and the on-screen text support it. NORA skips this call if the summary lists no key ideas. | One repair, and then every key idea counts as uncertain |
| `title` | A title of two to eight words | NORA builds a title from a specific subtopic, from frequent words of the transcript, or from the domain. |

If the model cannot be reached at all, for example because Ollama is not running or OpenRouter refuses the key, NORA tries `classify` a second time, and then the save stops. If the model fails later, the save stops at `summary`, or at `entities` when the second try fails too. It goes on without `verify` or `title`, so you still get a note.

`verify` compares the summary with its sources, so it can catch a claim that the reel never made. It cannot tell you whether the reel is right. By default NORA only counts contradicted claims. With `REWRITE_CONTRADICTED_CLAIMS=true` it has the summary rewritten and checks it again.

NORA also measures how many of the words on screen are spoken too. Below 0.25, which includes every reel without readable text, it tells the model to stay close to the transcript and to mark what is uncertain.

### 8. Write the files

NORA copies the chosen frames into the vault, writes the note, and adds the link to `processed.json`. It then deletes the working folder under `temp/`. After a save that failed or was stopped, it keeps that folder, including the video, so that you can look for the cause. Set `KEEP_TEMP_ON_FAILURE=false` if you do not want that.

## When NORA stops and asks

If a check in step 6 fails, Discord shows `⚠️ NORA paused due to transcript quality gate.` and a message like this one:

> No transcript detected (due to low word count (3<20), low lexical diversity (2<12)) (The detected transcript-caption topic overlap is 3, but the minimum required is 20.). Click **Try anyway** to force summarization.

The reasons after "due to" tell you what failed. Here the transcript has 3 words where 20 are needed, and 2 different words where 12 are needed. Ignore the sentence about the overlap unless the reason is `transcript does not match caption topics`, because NORA fills it with the first numbers it finds, whatever they count. The message also says "No transcript" when there is one and only the caption does not match.

**Try anyway** starts the save again from the download, without this check. The note then lists the reasons under `## Transcript Quality Warning` or `## Context Source`, so you can see later that it rests on weak material. Only the person who ran `/save` can use the button, and it works for five minutes. After that, run `/save` again.

If you set `TRANSCRIPT_GATE_ALLOW_FORCE=false`, the button still appears, but a press ends in `Forced processing failed: No transcript detected`.

## How long it takes

NORA starts with a fixed estimate: 18 seconds plus 0.75 seconds for each second of video, so about 40 seconds for a reel of 30 seconds. It also records in `eta-history.json` how long most steps take on your computer. As soon as a step has three records, the estimate for that step is the time that three out of four earlier runs stayed under.

When a save takes longer than the estimate, Discord shows `still working (past estimate)`. The message also shows `samples: 0` even after many saves. It shows the count of the step with the fewest records, and NORA never records how long it takes to extract the audio. The estimate still uses the records of the other steps.

Two saves run at the same time, and more wait for their turn. A `/saveall` uses one of those two places for each link. You can change the number with [`SAVE_MAX_CONCURRENT`](configuration.md#the-save-command).

For the functions behind each step, read [Architecture](architecture.md).
