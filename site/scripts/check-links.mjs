#!/usr/bin/env node
/**
 * Verify every internal href and local asset src in site/dist resolves under /nora.
 */
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const SITE_DIR = resolve(fileURLToPath(new URL('.', import.meta.url)), '..');
const DEFAULT_DIST_DIR = join(SITE_DIR, 'dist');
const SITE_BASE = '/nora';
const SITE_BASE_PREFIX = `${SITE_BASE}/`;
const EXTERNAL_SCHEME = /^(?:https?:|mailto:|tel:|javascript:|data:)/iu;

function walkHtml(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((d) => {
    const abs = join(dir, d.name);
    if (d.isDirectory()) return walkHtml(abs);
    return d.name.toLowerCase().endsWith('.html') ? [abs] : [];
  });
}

function insideOrEqual(base, target) {
  const rel = relative(base, target);
  return rel === '' || (!rel.startsWith('..') && !isAbsolute(rel));
}

function safeDecode(value) {
  try {
    return decodeURIComponent(value);
  } catch {
    return value;
  }
}

function decodeHtmlEntities(value) {
  return value
    .replace(/&amp;/gu, '&')
    .replace(/&#x27;/giu, "'")
    .replace(/&quot;/gu, '"')
    .replace(/&lt;/gu, '<')
    .replace(/&gt;/gu, '>');
}

function extractIds(html) {
  const ids = new Set();
  for (const match of html.matchAll(/\b(?:id|name)=(?:"([^"]+)"|'([^']+)')/giu)) {
    const raw = match[1] ?? match[2] ?? '';
    if (raw) ids.add(decodeHtmlEntities(raw).normalize('NFC'));
  }
  return ids;
}

function extractRefs(html) {
  const refs = [];
  for (const match of html.matchAll(/<([a-z][a-z0-9-]*)\b([^>]*)>/giu)) {
    const tag = match[1].toLowerCase();
    const attrs = match[2];
    if (tag === 'a' || tag === 'link' || tag === 'area') {
      const m = /\bhref=(?:"([^"]*)"|'([^']*)')/iu.exec(attrs);
      if (m) refs.push({ attr: 'href', tag, value: decodeHtmlEntities(m[1] ?? m[2] ?? '') });
    }
    if (tag === 'script' || tag === 'img' || tag === 'source' || tag === 'video' || tag === 'audio') {
      const m = /\bsrc=(?:"([^"]*)"|'([^']*)')/iu.exec(attrs);
      if (m) refs.push({ attr: 'src', tag, value: decodeHtmlEntities(m[1] ?? m[2] ?? '') });
    }
  }
  return refs;
}

function resolveDistFile(distDir, relPath) {
  const normalized = relPath.replace(/^\/+/, '');
  const candidate = resolve(distDir, normalized);
  if (!insideOrEqual(distDir, candidate)) return null;
  if (normalized === '' || relPath.endsWith('/')) {
    const index = join(candidate, 'index.html');
    return existsSync(index) && statSync(index).isFile() ? index : null;
  }
  if (existsSync(candidate) && statSync(candidate).isFile()) return candidate;
  const index = join(candidate, 'index.html');
  return existsSync(index) && statSync(index).isFile() ? index : null;
}

export function checkLinks(distDir = DEFAULT_DIST_DIR) {
  const dist = resolve(distDir);
  if (!existsSync(dist)) {
    throw new Error(`dist directory does not exist: ${dist}`);
  }
  const htmlFiles = walkHtml(dist);
  const idCache = new Map();
  const getIds = (file) => {
    let set = idCache.get(file);
    if (!set) {
      set = extractIds(readFileSync(file, 'utf8'));
      idCache.set(file, set);
    }
    return set;
  };

  const failures = [];
  let checked = 0;

  for (const file of htmlFiles) {
    const relFile = relative(dist, file).split(sep).join('/');
    const html = readFileSync(file, 'utf8');
    if (!idCache.has(file)) idCache.set(file, extractIds(html));

    for (const ref of extractRefs(html)) {
      const raw = ref.value.trim();
      if (!raw || raw === '#' || EXTERNAL_SCHEME.test(raw) || raw.startsWith('//')) continue;
      checked += 1;

      const hashIdx = raw.indexOf('#');
      const beforeHash = hashIdx === -1 ? raw : raw.slice(0, hashIdx);
      const hash = hashIdx === -1 ? '' : raw.slice(hashIdx + 1);
      const queryIdx = beforeHash.indexOf('?');
      const pathPart = queryIdx === -1 ? beforeHash : beforeHash.slice(0, queryIdx);

      let targetFile = file;
      if (pathPart.startsWith('/')) {
        if (pathPart !== SITE_BASE && !pathPart.startsWith(SITE_BASE_PREFIX)) {
          failures.push(`${relFile}: <${ref.tag} ${ref.attr}="${raw}"> missing ${SITE_BASE} base prefix`);
          continue;
        }
        const underBase =
          pathPart === SITE_BASE ? '' : safeDecode(pathPart.slice(SITE_BASE_PREFIX.length));
        targetFile = resolveDistFile(dist, underBase);
        if (!targetFile) {
          failures.push(`${relFile}: <${ref.tag} ${ref.attr}="${raw}"> target not found in dist`);
          continue;
        }
      } else if (pathPart !== '') {
        const joined = resolve(dirname(file), safeDecode(pathPart));
        if (!insideOrEqual(dist, joined)) {
          failures.push(`${relFile}: <${ref.tag} ${ref.attr}="${raw}"> escapes dist`);
          continue;
        }
        const relUnderDist = relative(dist, joined).split(sep).join('/');
        targetFile = resolveDistFile(dist, pathPart.endsWith('/') ? `${relUnderDist}/` : relUnderDist);
        if (!targetFile) {
          failures.push(`${relFile}: <${ref.tag} ${ref.attr}="${raw}"> target not found in dist`);
          continue;
        }
      }

      if (hash && targetFile.toLowerCase().endsWith('.html')) {
        const decodedHash = safeDecode(hash).normalize('NFC');
        if (!getIds(targetFile).has(decodedHash)) {
          failures.push(`${relFile}: <${ref.tag} ${ref.attr}="${raw}"> anchor #${decodedHash} not found`);
        }
      }
    }
  }

  if (failures.length > 0) {
    throw new Error(`check:links failed (${failures.length}):\n  - ${failures.join('\n  - ')}`);
  }
  return { files: htmlFiles.length, checked };
}

const entry = process.argv[1] ? pathToFileURL(process.argv[1]).href : '';
if (import.meta.url === entry) {
  try {
    const dir = process.argv[2] ? resolve(process.argv[2]) : DEFAULT_DIST_DIR;
    const { files, checked } = checkLinks(dir);
    console.log(`PASS check:links (${files} html files, ${checked} internal refs)`);
  } catch (error) {
    console.error(error instanceof Error ? error.message : String(error));
    process.exit(1);
  }
}
