# Extending NORA

Back to main [README](../README.md) · [All docs](README.md)

## Hooks

| Hook | Primary location | Idea |
|------|------------------|------|
| Slash commands, Discord UX | `bot.py` | New commands, views, progress messages |
| Pipeline: download, transcribe, gates, LLM, writers | `process_link.py` | New sources, prompts, stages, STT backend swap |
| Vision / pixels | `process_link.py` (`describe_frames_with_vision`, `_llm_chat_completion`) | Default path is OCR text only. Set `VISION_CONTEXT_ENABLED=true` to send selected frames to an OpenRouter vision model. |
| Tag vocabulary | `vocabulary.json` (copy from `vocabulary.example.json`), rules in `nora_tags.py` | Your facets, terms, aliases and confidence rules |
| Note shape and graph links | Writers in `process_link.py` (`_write_graph_notes`, etc.) | Extra folders, frontmatter, sections |
| Quality / gates | Env vars + `assess_*` / `build_obsidian_payload` | Stricter transcript or caption rules |

## Files of interest

- `bot.py` - Discord entrypoints
- `process_link.py` - pipeline, OCR + text LLM stages, note writers
- `nora_tags.py` - tag vocabulary: resolve, assign with confidence, review flags, change proposals
- `vocabulary.example.json` - default vocabulary; copy it to `vocabulary.json` to customize
- `.env.example` - environment template
- `processed.json` - local URL deduplication state
