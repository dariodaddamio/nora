# NORA docs

These pages take you from an empty folder to a vault that fills itself from the reels you save. Start with Setup, which ends with your first note.

You type `/save` in Discord with the link of an Instagram reel. The bot, which runs on your own computer, downloads the reel, turns the speech into text, reads the words on screen, and has a language model write the summary. Each reel becomes one Markdown file in your vault. The top of a finished note reads like this:

```markdown
# Feeding a Sourdough Starter

## TL;DR
- Feed the starter equal weights of starter, flour and water, and use it when it doubles.

## Key Ideas
- Keep 50 grams of starter and discard the rest before each feeding.
- Feed it 50 grams of flour and 50 grams of water.
- A starter that doubles within six hours is ready to bake with.
```

Below that come the takeaways, up to three frames from the reel, a count of the claims that the transcript or the on-screen text supports, the link, and the whole transcript. [Vault output](vault-output.md) shows the complete file.

## Read in this order

| Page | What you can do after it |
| --- | --- |
| [Setup](setup.md) | Install NORA, save a reel, and collect a whole channel with `/saveall` |
| [How it works](how-it-works.md) | Tell which step a save is in, and why NORA sometimes stops and asks |
| [Vault output](vault-output.md) | Find, search and safely edit what NORA writes, and change the tag list |
| [Configuration](configuration.md) | Look up any setting, its default, and what changing it does |
| [Stack and costs](stack-and-costs.md) | Choose a model, and know what a save costs and what leaves your computer |
| [Troubleshooting](troubleshooting.md) | Go from an error in Discord to its fix |

If you want to change the code, read [Architecture](architecture.md) and then [Extending](extending.md).

Something missing or wrong? Open an [issue](https://github.com/dariodaddamio/nora/issues).
