# Vault output

Back to main [README](../README.md)

## Folder layout

Inside `OBSIDIAN_VAULT_PATH`:

| Path | Role |
|------|------|
| `Instagram Notes/` | Primary video note per reel |
| `Assets/Instagram/` | Persisted keyframes for `## Visual Highlights` |

## Video note sections

- YAML frontmatter (metadata for queries/plugins)
- `## TL;DR`, `## Key Ideas`, `## Actionable Takeaways`
- `## Visual Highlights` (if frames selected)
- `## Verification` (if consistency check enabled)
- `## Context Source` / quality warnings when relevant
- `## Source`, `## Transcript`

## Example (one reel)

- `Instagram Notes/Sourdough Starter Feeding Schedule.md`
- `Assets/Instagram/2025-01-15-sourdough-starter-feeding-schedule/frame-01.jpg`

## Frontmatter (video note)

Common fields include:

- `type`: `video-note`
- `source_url`, `created_at`
- `title_generated_by`: `llm` (title LLM, `TITLE_STYLE=clean`), `heuristic`, `category`, `summary_heading`, or `fallback` (includes failed LLM title, failed summary-heading pick, or repair short-circuit)
- `alignment_score`
- `verification_supported_count`, `verification_uncertain_count`, `verification_contradicted_count`
- `category` (the domain), `subtopics`, `entities`, `tags`, `tag_confidence`, `tag_review`, `tag_review_reasons`, `vocabulary_version`, `status`
- Transcript/caption quality flags when gated or caption-primary

## Naming

- Default: clean title-based filenames (e.g. `Beginner Knife Skills.md`).
- `ALLOW_FILENAME_DATE_PREFIX=false` by default.
- `NOTE_FILENAME_STYLE=human` (spaces) or `slug`.
- Collisions: numeric suffixes `(2)`, `(3)` for different source URLs.

## Tags

Every note gets tags from one controlled vocabulary (`vocabulary.json`, or the shipped `vocabulary.example.json`). Tags read `facet/id`:

| Facet | How many | Set by |
|-------|----------|--------|
| `domain` | exactly 1 | the model, or the parent of the top topic |
| `topic` | 1-4 | the model, from the listed ids only |
| `tool` | 0-3 | the model or a tool entity that matches a listed id |
| `intent` | 0-1 | the model (`how-to`, `reference`, `insight`, `inspiration`, `case-study`) |
| `medium` | 1 | the URL (reel, post, video, article, repo, ...) |
| `source` | 0-1 | the URL host (instagram, x, youtube, github, web, ...) |

A model tag is applied only at or above `rules.accept_confidence` (default 0.6). Weaker ones are kept under `suggested`. Words that match no term are kept under `unmatched` as evidence for new terms. A note with no confident domain or topic gets `tag_review: true` and the reasons, instead of a guessed tag.

Synonyms merge through each term's `aliases` (case, plural, spaces and hyphens are ignored). Retired terms point at `replaced_by`. NORA never creates a term, hub page or entity page; the vocabulary changes only when you edit it.

Frontmatter fields: `tags`, `tag_confidence` (`tag score` pairs), `tag_review`, `tag_review_reasons`, `vocabulary_version`.

## Visual context

When enabled: keyframes via `ffmpeg`, OCR via **Tesseract** (not a learned vision model), rank by text richness and time spread, embed top 1–3 images in the note. The LLM stages only see **OCR text** in their prompts, not the JPEG pixels. If OCR fails, transcript-only context still runs. Limits and upgrade paths (stronger text models, vision APIs, forks): [stack-and-costs.md](stack-and-costs.md#keyframes-and-ocr-limits-and-improvements).
