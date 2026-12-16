#!/usr/bin/env node
/**
 * Read the verification ledger (../verification/<volume>/<chapter>.yml) and
 * write data/verification.json for the chapter pages. Runs before every build.
 *
 * Output shape:
 *   { generated, volumes: { uk: { 'GOV-4': { chapter, book, title, status, law_as_at,
 *     sources: [...], claims_to_check: [...], verified_by: [...], open_issues: [...] } } } }
 *
 * Also warns if data/series.json has drifted from ../series.yml.
 */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'yaml'

const webDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const repoDir = path.resolve(webDir, '..')
const ledgerDir = path.join(repoDir, 'verification')
const outFile = path.join(webDir, 'data', 'verification.json')

const STATUSES = new Set(['unverified', 'in-review', 'verified', 'needs-update'])

// YAML parses bare dates; keep them as YYYY-MM-DD strings.
function normalise(value) {
  if (value instanceof Date) return value.toISOString().slice(0, 10)
  if (Array.isArray(value)) return value.map(normalise)
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([k, v]) => [k, normalise(v)]))
  }
  return value
}

const volumes = {}
let count = 0
if (fs.existsSync(ledgerDir)) {
  for (const volume of fs.readdirSync(ledgerDir).sort()) {
    const dir = path.join(ledgerDir, volume)
    if (!fs.statSync(dir).isDirectory()) continue
    for (const file of fs.readdirSync(dir).filter(f => /\.ya?ml$/.test(f)).sort()) {
      const raw = parse(fs.readFileSync(path.join(dir, file), 'utf8')) ?? {}
      const entry = normalise(raw)
      const id = String(entry.chapter ?? path.parse(file).name)
      if (!STATUSES.has(entry.status)) {
        console.warn(`  ${volume}/${file}: unknown status "${entry.status}", treating as unverified`)
        entry.status = 'unverified'
      }
      volumes[volume] ??= {}
      volumes[volume][id] = {
        chapter: id,
        book: entry.book ?? null,
        title: entry.title ?? null,
        status: entry.status,
        law_as_at: entry.law_as_at ?? null,
        sources: entry.sources ?? [],
        claims_to_check: entry.claims_to_check ?? [],
        // Anonymous credit: never publish the login or name behind a credit_as.
        verified_by: (entry.verified_by ?? []).map(v => v.credit_as
          ? { credit_as: v.credit_as, role: v.role, date: v.date }
          : { github: v.github, name: v.name, role: v.role, date: v.date }),
        open_issues: entry.open_issues ?? [],
        file: `verification/${volume}/${file}`,
      }
      count++
    }
  }
} else {
  console.warn('  No verification/ directory found; every chapter will show as unverified.')
}

fs.writeFileSync(outFile, JSON.stringify({ generated: new Date().toISOString(), volumes }, null, 2) + '\n')
console.log(`Verification ledger: ${count} chapter file(s) -> ${path.relative(webDir, outFile)}`)

// Drift check between ../series.yml and data/series.json (warning only).
const seriesYml = path.join(repoDir, 'series.yml')
if (fs.existsSync(seriesYml)) {
  const yml = parse(fs.readFileSync(seriesYml, 'utf8'))
  const json = JSON.parse(fs.readFileSync(path.join(webDir, 'data', 'series.json'), 'utf8'))
  const summary = s => (s.volumes ?? []).map(v => `${v.id}:${v.status}:${v.title}`).join(',')
  if (summary(yml) !== summary(json)) {
    console.warn(`  data/series.json differs from series.yml\n    yml:  ${summary(yml)}\n    json: ${summary(json)}`)
  }
}
