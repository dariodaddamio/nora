import { defineConfig } from 'astro/config';
import mermaid from 'astro-mermaid';
import starlight from '@astrojs/starlight';
import starlightThemeBlack from 'starlight-theme-black';

export default defineConfig({
  site: 'https://dariodaddamio.github.io',
  base: '/nora',
  integrations: [
    mermaid({
      autoTheme: true,
    }),
    starlight({
      title: 'NORA',
      favicon: '/favicon.svg',
      plugins: [
        starlightThemeBlack({
          navLinks: [
            { label: 'Docs', link: '/setup/' },
            { label: 'Releases', link: 'https://github.com/dariodaddamio/nora/releases' },
          ],
        }),
      ],
      description:
        'Save Instagram reels from Discord into your Obsidian vault with local transcription and LLM notes.',
      social: [
        {
          icon: 'github',
          label: 'GitHub',
          href: 'https://github.com/dariodaddamio/nora',
        },
      ],
      sidebar: [
        { label: 'Home', link: '/' },
        { label: 'Setup', link: '/setup/' },
        { label: 'How it works', link: '/how-it-works/' },
        { label: 'Architecture', link: '/architecture/' },
        { label: 'Configuration', link: '/configuration/' },
        { label: 'Vault output', link: '/vault-output/' },
        { label: 'Stack and costs', link: '/stack-and-costs/' },
        { label: 'Extending', link: '/extending/' },
        { label: 'Troubleshooting', link: '/troubleshooting/' },
        {
          label: 'Project',
          items: [
            { label: 'Releases', link: 'https://github.com/dariodaddamio/nora/releases' },
            {
              label: 'Contributing',
              link: 'https://github.com/dariodaddamio/nora/blob/main/CONTRIBUTING.md',
            },
          ],
        },
      ],
    }),
  ],
});
