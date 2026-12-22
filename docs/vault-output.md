# Vault output

Back to main [README](../README.md)

NORA writes one Markdown file for each reel and adds a few frames from it. The file starts with a block of fields, called frontmatter, which you can search in Obsidian.

## Where the files go

| Path in the vault | What it holds |
| --- | --- |
| `Instagram Notes/` | One Markdown note for each saved reel |
| `Assets/Instagram/<date>-<title>/` | Up to three frames from that reel, as `frame-01.jpg` and so on |

NORA creates both folders when it first needs them. It writes nothing else into the vault: no index, topic or person pages, and it adds no links between notes. Notes that belong together share tags, and you can add your own links.

## A complete note

This note comes from a test run of NORA on a 24-second sample video. The speech and the model's answers were written for the test; NORA produced the layout, the fields, the frames and the on-screen text. The transcript is shortened here.

```markdown
---
type: "video-note"
source_url: "https://www.instagram.com/reel/EXAMPLE123/"
created_at: "2026-12-22T08:58:50"
title_generated_by: "llm"
alignment_score: "0.75"
verification_supported_count: 2
verification_uncertain_count: 1
verification_contradicted_count: 0
transcript_useful: True
transcript_quality_reasons: []
caption_available: True
caption_primary_context: False
transcript_caption_mismatch: False
transcript_caption_mismatch_reasons: []
category: "lifestyle"
subtopics:
  - "sourdough starter feeding"
  - "fermentation"
entities:
  - "Sourdough starter"
  - "Rubber band"
tags:
  - "domain/lifestyle"
  - "topic/cooking"
  - "intent/how-to"
  - "medium/reel"
  - "source/instagram"
tag_confidence:
  - "domain/lifestyle 0.90"
  - "topic/cooking 0.92"
  - "intent/how-to 0.85"
  - "medium/reel 1.00"
  - "source/instagram 1.00"
tag_review: False
tag_review_reasons: []
vocabulary_version: 1
status: "processed"
---
# Feeding a Sourdough Starter

## TL;DR
- Feed the starter equal weights of starter, flour and water, and use it when it doubles.

## Key Ideas
- Keep 50 grams of starter and discard the rest before each feeding.
- Feed it 50 grams of flour and 50 grams of water.
- A starter that doubles within six hours is ready to bake with.

## Actionable Takeaways
- Mark the jar with a rubber band after feeding so you can see when it doubles.

## Visual Highlights
- t=1.9s
  - ![[Assets/Instagram/2026-12-22-sourdough-starter-feeding-schedule/frame-01.jpg]]
  - OCR: Keep 50 g starter
- t=9.2s
  - ![[Assets/Instagram/2026-12-22-sourdough-starter-feeding-schedule/frame-02.jpg]]
  - OCR: Add 50 g flour + 50 g water

## Context Source
- Transcript remained primary context.

## Verification
- Supported claims: 2
- Uncertain claims: 1
- Contradicted claims: 0
- Uncertain: A starter that doubles within six hours is ready to bake with.

## Source
- Instagram link: https://www.instagram.com/reel/EXAMPLE123/

## Transcript

Today I will show you how I feed my sourdough starter. Keep fifty grams [...]
```

The model writes the part from the first heading to `## Actionable Takeaways`, so its wording and sometimes its headings vary. NORA adds everything else:

- `## Visual Highlights` appears when NORA could take frames. The time after `t=` is an estimate from the order of the frames. The `OCR` line is the text that Tesseract read in the frame, by optical character recognition, and it is missing when Tesseract read nothing.
- `## Transcript Quality Warning` appears when the transcript itself was weak and the note was written anyway.
- `## Context Source` is always there and says whether the transcript or the caption was the main source.
- `## Verification` is always there too. It counts the key ideas that the model checked against the transcript and on-screen text, and lists the uncertain ones. Three zeros mean that no key idea was checked, for example because you turned the check off.
- `## Transcript` holds the full text of the speech, so a search in Obsidian also finds words that the summary left out.

## The fields at the top

| Field | Meaning |
| --- | --- |
| `source_url`, `created_at` | The link you saved, and when NORA wrote the note |
| `title_generated_by` | `llm` for a title from the model, `fallback` when NORA had to build one itself, or the [`TITLE_STYLE`](configuration.md#titles-and-file-names) you chose |
| `alignment_score` | The share of the words on screen that are also spoken, from 0 to 1. It is `0.00` when no text was read. |
| `verification_supported_count` and the two after it | The same counts as in `## Verification` |
| `transcript_useful`, `transcript_quality_reasons` | Whether there was enough usable speech for the [transcript check](how-it-works.md#6-check-the-transcript), and why not |
| `caption_available`, `caption_primary_context` | Whether there was a caption, and whether it was the main source |
| `transcript_caption_mismatch` and its reasons | Whether the transcript and the caption share too few words |
| `category` | The domain tag without its prefix |
| `subtopics` | Up to six short phrases from the model |
| `entities` | Up to 20 people, tools, brands or ideas with a confidence of at least 0.55 |
| `tags`, `tag_confidence` | The tags, and how sure the model was of each |
| `tag_review`, `tag_review_reasons` | `True` when no domain or topic was certain enough, with the reason |
| `vocabulary_version` | The version of the tag list that was used |

With `PIPELINE_MODE=basic` a note has no fields, tags or frames at all: only the model's summary, the link, and the transcript.

## File names and your edits

The file name is the note's title without the characters that file systems refuse, for example `Sourdough Starter Feeding Schedule.md`. The heading inside the note comes from the summary, so the two can differ. If another reel already has that name, NORA adds ` (2)`, ` (3)` and so on.

You can edit a note, because NORA does not touch it while its link is in `processed.json` and the file is still where that list says. `/save` then returns the file as it is, and `/saveall` skips the link.

NORA makes the note again in two cases:

- **The link is not in `processed.json`.** You deleted that file, started NORA from another folder, or lost the entry when [two saves ran at once](troubleshooting.md#a-reel-was-saved-twice).
- **You use `/save` and the file is gone from its place.** You renamed it, moved it, or deleted it. NORA still finds it if it has its old name in the `Instagram Notes` folder of the current vault.

If the new note gets the same file name as one that you edited, **NORA writes over your edits**, because it recognizes its own note by the `source_url` field. With another title it becomes a second file, and yours stays. So keep `processed.json`, and keep a backup of the notes you edit.

The frames folder is named after the date and the title. Two reels that get the same title on the same day therefore share it. The frames of the second replace those of the first that have the same number, so the first note can show pictures from the other reel.

## Tags

The model may use only the tags in a fixed list, the vocabulary. If it could invent tags, `recipe`, `recipes` and `cooking` would end up on three separate groups of notes. A tag has a facet, which says what kind of tag it is, and an id: `topic/cooking`.

| Facet | How many on a note | Who sets it |
| --- | --- | --- |
| `domain` | 0 or 1 | The model, or the parent of the most certain topic |
| `topic` | 0 to 4 | The model |
| `tool` | 0 to 3 | The model, or a tool or brand it found that is in the vocabulary |
| `intent` | 0 or 1 | The model: `how-to`, `reference`, `insight`, `inspiration` or `case-study` |
| `medium` | 1 | NORA, which sets `medium/reel` |
| `source` | 1 | NORA, which sets `source/instagram` |

These numbers are for the vocabulary that comes with NORA. In your own, the `rules` set the limits and the confidence, and NORA adds `medium/reel` and `source/instagram` only if they are among the terms.

The model gives each tag a confidence from 0 to 1, and NORA applies the ones at 0.6 or higher. Weaker tags, and words that are not in the vocabulary, are left out of the note. If that leaves no domain or no topic, NORA sets `tag_review` to `True` and does not guess. Search your vault for that field now and then to find notes to tag by hand.

### Change the vocabulary

NORA starts with 10 domains, 32 topics and 8 tools, in [`vocabulary.example.json`](../vocabulary.example.json). To use your own:

1. Copy the file to `vocabulary.json` in the `nora` folder. NORA uses that file as soon as it exists, and Git ignores it.
2. Edit the `terms`. A topic needs a `parent`, which is one of the domains. In `aliases`, list other words for the same thing: `recipes` is an alias of `cooking`, so both become `topic/cooking`. Upper and lower case, plurals, spaces and hyphens make no difference.
3. To replace a term, keep it and add `"status": "retired"` and `"replaced_by": "topic/new-id"`. The old word then leads to the new tag.
4. Raise `version`. Each note records it, so you can see which list tagged it.
5. Check the file, from the `nora` folder. On macOS or Linux:

   ```bash
   .venv/bin/python nora_tags.py check
   ```

   On Windows:

   ```powershell
   .\.venv\Scripts\python.exe nora_tags.py check
   ```

   It prints the version and the number of active terms, such as `{"version": 1, "terms": 70}`. If something is wrong, such as a word that leads to two terms, it stops with a `VocabularyError` that names it.

NORA reads the file again for every save, so you do not have to restart the bot. Notes that you already have keep their old tags.
