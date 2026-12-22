# Extending NORA

Back to main [README](../README.md) · [All docs](README.md)

Read [Architecture](architecture.md) first for how the parts of NORA fit together. The table below names the function to open for the changes you are most likely to want.

Many wishes need no code. Other tags belong in [`vocabulary.json`](vault-output.md#change-the-vocabulary), and strictness, titles and frames have [settings](configuration.md).

| You want to | Change | Keep in mind |
| --- | --- | --- |
| Add a Discord command | `run` in [`bot.py`](../bot.py), next to `save` and `saveall` | `bot.py` syncs the commands once, when it connects |
| Accept links from another site | `INSTAGRAM_URL_RE` in both `bot.py` and [`process_link.py`](../process_link.py) | The folder names, the title rules and `intake_type="instagram"` also assume Instagram |
| Use another speech model | `_whisper_model` in `process_link.py` | It loads `base` on the processor. `transcribe_audio` has to return plain text. |
| Read text in another language | `_ocr_image_text` in `process_link.py` | `-l eng` is fixed there, and Tesseract needs the data for the other language |
| Change what the model is asked | `classify_video`, `extract_entities`, `generate_video_summary` in `process_link.py` | `verify_note_consistency` reads the bullets under `## Key Ideas`, so keep that heading |
| Use another model provider | `_llm_chat_completion` in `process_link.py` | All calls go through it |
| Add a field or section to the note | `_write_graph_notes` in `process_link.py` | It writes `source_url`, which NORA uses to recognize its own note |
| Change how tags are chosen | `assign_tags` in [`nora_tags.py`](../nora_tags.py) | Limits and confidence are in `rules` in the vocabulary file |

`nora_tags.py` also contains functions that propose, merge and retire terms, such as `propose_vocabulary`. No command in this repository calls them.

## Try a change

The repository has no automated tests. For tags, you can work without Discord, without a model and without installed packages. If your system has no `python` command, write `python3`:

```bash
python nora_tags.py check
python nora_tags.py prompt
echo '{"proposals":[{"tag":"topic/recipes","confidence":0.9}],"url":"https://www.instagram.com/reel/x/","intake_type":"instagram"}' | python nora_tags.py assign
```

`check` validates the vocabulary, `prompt` prints the tag list as the model sees it, and `assign` shows which tags a proposal leads to. The last command returns `topic/cooking`, its domain `domain/lifestyle`, `medium/reel` and `source/instagram`.

For everything else, [start the bot](setup.md#start-the-bot) with a test vault and save a real reel. `KEEP_TEMP=true` keeps the frames and the audio, so you can see what the model had to work with. [CONTRIBUTING.md](../CONTRIBUTING.md) explains how to send your change.
