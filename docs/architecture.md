# Architecture

Back to main [README](../README.md) · [How it works](how-it-works.md)

NORA is four Python files and a tag list. [How it works](how-it-works.md) describes the steps of a save, and the tables below name the function behind each one, the lines it prints, and the state that saves share.

## Files

| File | What it does |
| --- | --- |
| `bot.py` | Connects to Discord, registers `/save` and `/saveall`, and posts progress and errors |
| `process_link.py` | Everything between a link and a note: download, frames, transcription, transcript check, calls to the model, and writing |
| `nora_tags.py` | Loads the vocabulary, turns the model's proposals into tags, and has a small command line |
| `nora_edition.py` | One switch, `REGISTER_SAVE_COMMANDS`, which decides whether `bot.py` registers the two commands |
| `vocabulary.example.json` | The tag list that NORA uses until you make a `vocabulary.json` |

`bot.py` runs in one `asyncio` loop. The work on a reel is ordinary blocking code, so the bot hands it to a thread with `asyncio.to_thread` and can answer other commands meanwhile.

## From step to function

All of these are in `process_link.py`, and `process_instagram_link_detailed` calls them in this order. For `/save`, `bot.py` calls `estimate_processing_for_url` first. That runs `fetch_video_metadata`, so Instagram can be contacted before the vault and `processed.json` are checked.

| Step | Function | Detail |
| --- | --- | --- |
| Check the vault | `resolve_output` | Raises `OutputConfigError` |
| Read length and caption | `fetch_video_metadata` | `yt_dlp --dump-single-json --skip-download`. A successful result is kept for 90 seconds, so that the estimate and the run share one call. A failed one is not kept, so the run asks again, up to twice. |
| Download | `download_instagram_video` | Runs `python -m yt_dlp` with the same Python as the bot |
| Audio | `extract_audio` | Runs in a second thread next to the frames |
| Frames and on-screen text | `extract_keyframes`, `analyze_frames_with_ocr`, `select_best_frames` | An error here empties the visual context, and the run goes on. `extract_keyframes` passes `-vsync`, which ffmpeg 9 no longer accepts. |
| Pictures to a model, optional | `describe_frames_with_vision` | Runs in both modes. An error returns an empty text. |
| Speech | `transcribe_audio` | `faster-whisper`, model `base`, on the processor with `int8`. It is loaded at the first use and then kept in memory. |
| Transcript check | `decide_transcript_gate` | Returns `normal`, `caption_primary`, `forced` or `blocked`. `blocked` raises `LowTranscriptSignalError`, which `bot.py` turns into **Try anyway**. |
| Calls to the model | `build_obsidian_payload` | The five calls, their retries, and the tags |
| Writing | `persist_selected_frames`, `_write_graph_notes` | With `PIPELINE_MODE=basic`, `summarize_transcript` and `emit_note` replace this step and the one before |
| Cleaning up | `cleanup_temp_paths` | Always runs, also after an error |

## Calls to the model

Every call goes through `_llm_chat_completion`. With a key it posts to OpenRouter and waits up to 120 seconds; without one it posts to Ollama on `localhost:11434` and waits up to 600 seconds. It does not retry by itself.

| Stage in the log | When |
| --- | --- |
| `classify`, `entities`, `summary` | Every save in `graph` mode |
| `verify` | When `CONSISTENCY_CHECK_ENABLED` is on, or the on-screen text and the speech differ a lot, and the summary has bullets that start with `-` under `## Key Ideas` |
| `title` | When `TITLE_STYLE` is `clean` |
| `vision` | When `VISION_CONTEXT_ENABLED` is on and there is a key. It runs before the transcription. |
| `rewrite:contradictions`, then `verify` again | When rewriting is on and a claim is contradicted |
| `classify:fallback`, `entities:fallback` | The first call failed or did not return JSON |
| `repair:classification`, `repair:entities` | After each of those fallbacks |
| `repair:verification` | `verify` did not return JSON |
| `summary:basic` | When `PIPELINE_MODE` is not `graph`, in place of all the others except `vision` |

`nora_tags.assign_tags` has the last word on tags. It drops each proposal that is not in the vocabulary or is below `accept_confidence`, adds the domain of the most certain topic if the model gave none, and sets the medium and the source without asking the model, if the vocabulary has them.

## The log

A save prints lines like these, here from a test run with a local stand-in for the model:

```text
[PIPELINE] ⏱️ RUN start video_duration=24.0s eta=36.0s
[PIPELINE] ▶️ START extract audio
[PIPELINE] ✅ DONE extract audio (0.07s)
[LLM] 🧠 START stage=classify provider=ollama model=llama3.1:latest
[PIPELINE] ✅ RUN done total=2.34s status=success
[LLM] SUMMARY calls=5 elapsed=0.01s stages=classify:1, entities:1, summary:1, title:1, verify:1
```

After `SUMMARY` comes a line with `TIMING`, which lists the seconds for each step. When two saves overlap, these two lines mix their numbers, because the counters are shared.

## State

| State | Where | Shared by |
| --- | --- | --- |
| Saved links | `processed.json` in the folder where the bot was started | All saves. It is read when a run starts and written whole at its end, without a lock. |
| Durations | The file in `ETA_HISTORY_PATH` | All saves, with a lock |
| Working files | `temp/<date>-<time>/`, to the second | One save, or two that start in the same second |
| Places for running saves | `_save_semaphore`, with `SAVE_MAX_CONCURRENT` places | `/save`, **Try anyway**, and each link of `/saveall` |
| A running `/saveall` | One lock for each Discord server | `/saveall` in that server |

Because of the first and the third row, two saves at once can lose an entry in `processed.json` or mix their working files. `SAVE_MAX_CONCURRENT=1` avoids both.
