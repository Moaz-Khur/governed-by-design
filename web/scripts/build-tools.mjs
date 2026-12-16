#!/usr/bin/env node
/**
 * Read ../tools.yml and write data/tools.json for the /tools page and the
 * "Tools for this chapter" panel on chapter pages. Runs before every build,
 * like build-verification.mjs. tools.yml is validated by ../scripts/tools.py
 * in CI; this script only reshapes it.
 *
 * Output shape:
 *   { generated, as_at, controls: { id: label }, categories: [ { id, label } ],
 *     chapters: { 'GOV-4': { book, number, title, path } },
 *     tools: [ { id, name, url, licence, maintainer, esploro, category, what,
 *                controls: [...], chapters: [...], books: [...], status, as_at } ] }
 */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'yaml'

const webDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const repoDir = path.resolve(webDir, '..')
const toolsFile = path.join(repoDir, 'tools.yml')
const outFile = path.join(webDir, 'data', 'tools.json')

const BOOKS = { GOV: 'governance', ARC: 'architecture', IMP: 'implementation' }

// Category labels, in display order. Keep in step with scripts/schema/tools.schema.json.
const CATEGORIES = [
  ['policy-enforcement', 'Policy enforcement'],
  ['audit-and-evidence', 'Audit and evidence'],
  ['observability', 'Observability'],
  ['model-risk-and-validation', 'Model risk and validation'],
  ['explainability-and-fairness', 'Explainability and fairness'],
  ['adversarial-testing', 'Adversarial testing'],
  ['privacy-and-pii', 'Privacy and PII'],
  ['agent-frameworks', 'Agent frameworks'],
  ['protocols', 'Protocols'],
  ['resilience', 'Resilience'],
  ['data-and-ml-ops', 'Data and MLOps'],
  ['quant-and-markets', 'Quant and markets'],
  ['governance-frameworks', 'Governance frameworks'],
]

// Turn a LaTeX chapter title into plain text.
function plain(title) {
  return title
    .replace(/\\&/g, '&')
    .replace(/\\[a-zA-Z]+\{([^}]*)\}/g, '$1')
    .replace(/``|''/g, '"')
    .replace(/---/g, '—')
    .replace(/--/g, '–')
    .replace(/~/g, ' ')
    .trim()
}

// Chapter titles from the LaTeX sources, keyed by chapter id.
function chapterTitles() {
  const out = {}
  for (const [prefix, book] of Object.entries(BOOKS)) {
    const dir = path.join(repoDir, 'latex', book, 'chapters')
    if (!fs.existsSync(dir)) continue
    for (const file of fs.readdirSync(dir)) {
      const m = file.match(new RegExp(`^${prefix}-(\\d+)\\.tex$`))
      if (!m) continue
      const tex = fs.readFileSync(path.join(dir, file), 'utf8')
      const t = tex.match(/\\chapter\{([^}]+)\}/)
      const id = `${prefix}-${m[1]}`
      out[id] = { book, number: Number(m[1]), title: t ? plain(t[1]) : id, path: `/${book}/${id.toLowerCase()}` }
    }
  }
  return out
}

if (!fs.existsSync(toolsFile)) {
  console.warn('  No tools.yml found; the Tools page will be empty.')
}
const data = fs.existsSync(toolsFile) ? (parse(fs.readFileSync(toolsFile, 'utf8')) ?? {}) : {}
const chapters = chapterTitles()
const tools = (data.tools ?? []).map(t => ({
  id: t.id,
  name: t.name,
  url: t.url,
  licence: t.licence,
  maintainer: t.maintainer,
  esploro: Boolean(t.esploro),
  category: t.category,
  what: t.what,
  controls: t.controls ?? [],
  chapters: (t.chapters ?? []).filter(c => chapters[c] || console.warn(`  ${t.id}: unknown chapter ${c}`) || false),
  books: [...new Set((t.chapters ?? []).map(c => BOOKS[c.split('-')[0]]).filter(Boolean))],
  status: t.status,
  as_at: String(t.as_at ?? data.as_at ?? ''),
}))

const out = {
  generated: new Date().toISOString(),
  as_at: String(data.as_at ?? ''),
  controls: data.controls ?? {},
  categories: CATEGORIES.map(([id, label]) => ({ id, label })),
  chapters,
  tools,
}
fs.writeFileSync(outFile, JSON.stringify(out, null, 2) + '\n')
console.log(`Tools: ${tools.length} tool(s) -> ${path.relative(webDir, outFile)}`)
