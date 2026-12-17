#!/usr/bin/env node
/**
 * Generate site/src/content/docs/*.md from docs/*.md with Starlight frontmatter
 * and rewritten links. Fails loudly on missing source files or broken links.
 */
import {
  existsSync,
  mkdirSync,
  readdirSync,
  readFileSync,
  rmSync,
  writeFileSync,
} from 'node:fs';
import { isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SITE_DIR = resolve(fileURLToPath(new URL('.', import.meta.url)), '..');
const DEFAULT_REPO_ROOT = resolve(SITE_DIR, '..');
const DEFAULT_DOCS_DIR = join(DEFAULT_REPO_ROOT, 'docs');
const DEFAULT_OUT_DIR = join(SITE_DIR, 'src', 'content', 'docs');

const SITE_BASE = '/nora';
const SITE_BASE_PREFIX = `${SITE_BASE}/`;
const REPO_BLOB_BASE = 'https://github.com/dariodaddamio/nora/blob/main/';
const REPO_EDIT_BASE = 'https://github.com/dariodaddamio/nora/edit/main/docs/';

const PAGES = [
  {
    src: 'README.md',
    slug: 'index',
    title: 'Home',
    description:
      'NORA turns Instagram reels from Discord into Obsidian notes with local transcription and LLM summarization.',
    template: 'splash',
    hero: {
      title: 'NORA',
      tagline:
        'Save Instagram reels from Discord into your Obsidian vault with local transcription and LLM notes.',
      actions: [
        { text: 'Setup', link: '/nora/setup/' },
        {
          text: 'View on GitHub',
          link: 'https://github.com/dariodaddamio/nora',
          variant: 'minimal',
        },
      ],
    },
    intro:
      'NORA is a local Discord bot and pipeline. Slash commands download a reel, optionally run keyframes and OCR, transcribe with Whisper, then classify and summarize into markdown your vault can link together.',
    friendlyLinkLabels: true,
  },
  {
    src: 'setup.md',
    description: 'Install NORA, configure Discord, and run the bot.',
  },
  {
    src: 'how-it-works.md',
    description: 'Pipeline from Discord slash commands to Obsidian vault notes.',
  },
  {
    src: 'architecture.md',
    description: 'Command layer, pipeline stages, gates, and temp behavior.',
  },
  {
    src: 'configuration.md',
    description: 'Environment variables and discrete options for NORA.',
  },
  {
    src: 'vault-output.md',
    description: 'Note folders, frontmatter, and graph links in the vault.',
  },
  {
    src: 'stack-and-costs.md',
    description: 'Local stack, models, OCR, and where cost accrues.',
  },
  {
    src: 'extending.md',
    title: 'Extending',
    description: 'Hooks and files of interest for customizing NORA.',
  },
  {
    src: 'troubleshooting.md',
    description: 'Common failures and how to recover.',
  },
];

function parseArgs(argv) {
  const opts = {
    docsDir: DEFAULT_DOCS_DIR,
    repoRoot: DEFAULT_REPO_ROOT,
    outDir: DEFAULT_OUT_DIR,
    all: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--docs-dir') opts.docsDir = resolve(argv[++i]);
    else if (arg === '--repo-root') opts.repoRoot = resolve(argv[++i]);
    else if (arg === '--out-dir') opts.outDir = resolve(argv[++i]);
    else if (arg === '--all') opts.all = true;
    else throw new Error(`Unknown argument: ${arg}`);
  }
  return opts;
}

function inside(base, target) {
  const rel = relative(base, target);
  return rel !== '' && !rel.startsWith('..') && !isAbsolute(rel);
}

function encodePathSegments(relPosix) {
  return relPosix
    .split('/')
    .map((segment) => encodeURIComponent(segment))
    .join('/');
}

function splitTargetAndSuffix(raw) {
  const trimmed = raw.trim();
  let target = trimmed;
  let titlePart = '';
  if (trimmed.startsWith('<')) {
    const close = trimmed.indexOf('>');
    if (close !== -1) {
      target = trimmed.slice(1, close);
      titlePart = trimmed.slice(close + 1);
    }
  } else {
    const match = /^(\S+)([\t ]+.*)?$/u.exec(trimmed);
    if (match) {
      target = match[1];
      titlePart = match[2] ?? '';
    }
  }
  const hashIdx = target.indexOf('#');
  const beforeHash = hashIdx === -1 ? target : target.slice(0, hashIdx);
  const hash = hashIdx === -1 ? '' : target.slice(hashIdx);
  const queryIdx = beforeHash.indexOf('?');
  const pathPart = queryIdx === -1 ? beforeHash : beforeHash.slice(0, queryIdx);
  const query = queryIdx === -1 ? '' : beforeHash.slice(queryIdx);
  return { pathPart, query, hash, titlePart };
}

function safeDecode(value) {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

function yamlStr(value) {
  return JSON.stringify(String(value));
}

function renderFrontmatter(page) {
  const lines = ['---', `title: ${yamlStr(page.title)}`];
  if (page.description) lines.push(`description: ${yamlStr(page.description)}`);
  if (page.slug && page.slug !== 'index') {
    lines.push(`slug: ${yamlStr(page.slug)}`);
  }
  if (page.template) lines.push(`template: ${yamlStr(page.template)}`);
  if (page.editUrl) lines.push(`editUrl: ${yamlStr(page.editUrl)}`);
  if (page.hero) {
    lines.push('hero:');
    lines.push(`  title: ${yamlStr(page.hero.title)}`);
    lines.push(`  tagline: ${yamlStr(page.hero.tagline)}`);
    if (page.hero.actions?.length) {
      lines.push('  actions:');
      for (const action of page.hero.actions) {
        lines.push(`    - text: ${yamlStr(action.text)}`);
        lines.push(`      link: ${yamlStr(action.link)}`);
        if (action.variant) {
          lines.push(`      variant: ${yamlStr(action.variant)}`);
        }
      }
    }
  }
  lines.push('---', '');
  return lines.join('\n');
}

function stripHeaderAndBreadcrumb(lines) {
  let idx = 0;
  while (idx < lines.length && lines[idx].trim() === '') idx += 1;
  let heading = '';
  if (idx < lines.length && lines[idx].startsWith('# ')) {
    heading = lines[idx].slice(2).trim();
    idx += 1;
  }
  while (idx < lines.length && lines[idx].trim() === '') idx += 1;
  if (
    idx < lines.length &&
    /^Back to main \[README\]\(\.\.\/README\.md\)/u.test(lines[idx].trim())
  ) {
    idx += 1;
    while (idx < lines.length && lines[idx].trim() === '') idx += 1;
  }
  return { heading, bodyStartLine: idx + 1, bodyLines: lines.slice(idx) };
}

function rewriteLineLinks(line, lineNo, page, ctx) {
  const token = /(`+[^`]*`+)|(?<!!)\[((?:[^[\]`]|`+[^`]*`+)+)\]\(([^)]+)\)/gu;
  return line.replace(token, (full, codeSpan, label, rawTarget) => {
    if (codeSpan !== undefined) return codeSpan;
    const { pathPart, query, hash, titlePart } = splitTargetAndSuffix(rawTarget);
    if (!pathPart && hash) return full;
    if (/^(?:https?:|mailto:|tel:)/iu.test(pathPart)) return full;

    if (pathPart.startsWith('/')) {
      if (pathPart !== SITE_BASE && !pathPart.startsWith(SITE_BASE_PREFIX)) {
        ctx.errors.push(
          `${page.src}:${lineNo}: root-relative link "${pathPart}" must start with ${SITE_BASE_PREFIX}`,
        );
        return full;
      }
      const stripped =
        pathPart === SITE_BASE
          ? ''
          : safeDecode(pathPart.slice(SITE_BASE_PREFIX.length))
              .replace(/\/+$/u, '')
              .normalize('NFC');
      if (!ctx.validSlugs.has(stripped)) {
        ctx.errors.push(`${page.src}:${lineNo}: broken site link "${rawTarget}" (page not found)`);
        return full;
      }
      return full;
    }

    if (pathPart.startsWith('../')) {
      const decoded = safeDecode(pathPart);
      const resolved = resolve(ctx.repoRoot, decoded.slice(3));
      if (!inside(ctx.repoRoot, resolved) || !existsSync(resolved)) {
        ctx.errors.push(
          `${page.src}:${lineNo}: broken repository link "${rawTarget}" (missing file)`,
        );
        return full;
      }
      const relPosix = relative(ctx.repoRoot, resolved).split(sep).join('/');
      return `[${label}](${REPO_BLOB_BASE}${encodePathSegments(relPosix)}${query}${hash}${titlePart})`;
    }

    const normalized = safeDecode(pathPart).replace(/^\.\//u, '').normalize('NFC');
    const targetPage = ctx.pageBySrc.get(normalized);
    if (!targetPage) {
      ctx.errors.push(`${page.src}:${lineNo}: broken doc link "${rawTarget}" (page not found)`);
      return full;
    }
    const nextLabel =
      page.friendlyLinkLabels && label.trim() === targetPage.src ? targetPage.title : label;
    return `[${nextLabel}](${targetPage.href}${query}${hash}${titlePart})`;
  });
}

function buildPageList(docsDir, includeAll) {
  const known = new Map(PAGES.map((p) => [p.src.normalize('NFC'), p]));
  if (!includeAll) {
    return PAGES.map((p) => ({ ...p, src: p.src.normalize('NFC') }));
  }
  const files = readdirSync(docsDir, { withFileTypes: true })
    .filter((d) => d.isFile() && d.name.toLowerCase().endsWith('.md'))
    .map((d) => d.name.normalize('NFC'))
    .sort((a, b) => a.localeCompare(b));
  return files.map((name) => {
    const meta = known.get(name);
    if (meta) return { ...meta, src: name };
    const stem = name.slice(0, -3).normalize('NFC');
    return { src: name, slug: stem.toLowerCase() };
  });
}

export function syncDocs(options = {}) {
  const docsDir = resolve(options.docsDir ?? DEFAULT_DOCS_DIR);
  const repoRoot = resolve(options.repoRoot ?? DEFAULT_REPO_ROOT);
  const outDir = resolve(options.outDir ?? DEFAULT_OUT_DIR);
  const includeAll = Boolean(options.all);

  const rawPages = buildPageList(docsDir, includeAll);
  const errors = [];
  const loaded = [];
  const seenSlugs = new Set();

  for (const spec of rawPages) {
    const abs = join(docsDir, spec.src);
    if (!existsSync(abs)) {
      errors.push(`${spec.src}: source file missing (${abs})`);
      continue;
    }
    const text = readFileSync(abs, 'utf8').replace(/\r\n/gu, '\n');
    const lines = text.split('\n');
    const { heading, bodyStartLine, bodyLines } = stripHeaderAndBreadcrumb(lines);
    const stem = spec.src.slice(0, -3).normalize('NFC');
    const slug = (spec.slug ?? stem.toLowerCase()).normalize('NFC');
    const title = spec.title ?? (heading || stem);
    const outFile = slug === 'index' ? 'index.md' : `${stem}.md`;
    const routeKey = slug === 'index' ? '' : slug;
    const href =
      slug === 'index' ? SITE_BASE_PREFIX : `${SITE_BASE_PREFIX}${encodePathSegments(slug)}/`;

    if (seenSlugs.has(routeKey)) {
      errors.push(`${spec.src}: duplicate slug "${slug}"`);
      continue;
    }
    seenSlugs.add(routeKey);

    loaded.push({
      ...spec,
      slug,
      routeKey,
      title,
      outFile,
      href,
      editUrl: `${REPO_EDIT_BASE}${encodeURIComponent(spec.src)}`,
      bodyStartLine,
      bodyLines,
    });
  }

  const pageBySrc = new Map(loaded.map((p) => [p.src, p]));
  const validSlugs = new Set(loaded.map((p) => p.routeKey));
  const ctx = { docsDir, repoRoot, pageBySrc, validSlugs, errors };

  const outputs = [];
  for (const page of loaded) {
    const rewritten = [];
    let fence = null;
    for (let i = 0; i < page.bodyLines.length; i += 1) {
      const line = page.bodyLines[i];
      const fenceMatch = /^\s*(`{3,}|~{3,})/u.exec(line);
      if (fenceMatch) {
        const marker = fenceMatch[1][0];
        const len = fenceMatch[1].length;
        if (!fence) fence = { marker, len };
        else if (fence.marker === marker && len >= fence.len) fence = null;
        rewritten.push(line);
        continue;
      }
      if (fence) {
        rewritten.push(line);
      } else {
        rewritten.push(rewriteLineLinks(line, page.bodyStartLine + i, page, ctx));
      }
    }

    const introBlock = page.intro ? `${page.intro}\n\n` : '';
    const body = rewritten.join('\n').replace(/^\n+/u, '').replace(/\n+$/u, '');
    const content = `${renderFrontmatter(page)}${introBlock}${body}\n`;
    outputs.push({ outFile: page.outFile, content });
  }

  if (errors.length > 0) {
    throw new Error(`sync-docs failed (${errors.length}):\n  - ${errors.join('\n  - ')}`);
  }

  rmSync(outDir, { recursive: true, force: true });
  mkdirSync(outDir, { recursive: true });
  for (const { outFile, content } of outputs) {
    writeFileSync(join(outDir, outFile), content, 'utf8');
  }
  return outputs.length;
}

const entry = process.argv[1] ? pathToFileURL(process.argv[1]).href : '';
if (import.meta.url === entry) {
  try {
    const opts = parseArgs(process.argv.slice(2));
    const count = syncDocs(opts);
    console.log(`PASS sync-docs (${count} pages)`);
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(1);
  }
}
