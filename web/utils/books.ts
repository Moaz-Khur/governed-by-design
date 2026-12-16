import series from '~/data/series.json'
import { BOOK_PREFIX, type BookId } from './links'

export interface BookInfo {
  id: BookId
  prefix: string
  title: string
  path: string
  chapters: number
  audience: string
  summary: string
  description: string
  topics: string[]
  sections: { title: string, chapters: string, description: string }[]
}

const uk = series.volumes.find(v => v.id === 'uk')!
const chapterCount = (id: BookId) => uk.books?.find(b => b.id === id)?.chapters ?? 0

export const BOOKS: Record<BookId, BookInfo> = {
  governance: {
    id: 'governance',
    prefix: BOOK_PREFIX.governance,
    title: 'Governance & Risk',
    path: '/governance',
    chapters: chapterCount('governance'),
    audience: 'Boards, chief risk officers, compliance and risk functions',
    summary: 'Oversight, regulatory obligations and risk management for AI agents in UK banking.',
    description: 'For those accountable for AI systems in a bank. It covers how AI agents work at a conceptual level, the risks they introduce, how existing UK regulation applies to them, and the governance arrangements that support safe deployment.',
    topics: ['SS1/23', 'Operational resilience', 'Consumer Duty', 'SM&CR', 'UK GDPR'],
    sections: [
      { title: 'Context', chapters: '1-3', description: 'AI agents and the UK regulatory landscape' },
      { title: 'Regulatory deep dives', chapters: '4-8', description: 'Specific requirements in depth' },
      { title: 'Governance and monitoring', chapters: '9-11', description: 'Control frameworks and monitoring' },
      { title: 'Case studies', chapters: '12-13', description: 'Worked governance scenarios' },
      { title: 'Looking ahead', chapters: '14-15', description: 'Practical guidance and outlook' },
    ],
  },
  architecture: {
    id: 'architecture',
    prefix: BOOK_PREFIX.architecture,
    title: 'Architecture & Strategy',
    path: '/architecture',
    chapters: chapterCount('architecture'),
    audience: 'CTOs, CIOs, enterprise architects, technical programme managers',
    summary: 'System design, platform decisions and the trade-offs behind them.',
    description: 'Architectural patterns for AI agent platforms in regulated banking, with the reasoning behind each decision: the trade-offs, constraints and strategic considerations that shape a platform.',
    topics: ['System design', 'Policy enforcement', 'Resilience', 'Observability'],
    sections: [
      { title: 'Strategic context', chapters: '1-3', description: 'Business case and governance constraints' },
      { title: 'Platform architecture', chapters: '4-8', description: 'Core architectural patterns' },
      { title: 'Integration', chapters: '9-11', description: 'MCP, A2A and observability' },
      { title: 'Operations', chapters: '12-15', description: 'Deployment, cost and scaling' },
      { title: 'Decision making', chapters: '16-19', description: 'Case studies and lessons' },
    ],
  },
  implementation: {
    id: 'implementation',
    prefix: BOOK_PREFIX.implementation,
    title: 'Implementation & Operations',
    path: '/implementation',
    chapters: chapterCount('implementation'),
    audience: 'Software, ML and platform engineers, SREs',
    summary: 'Code patterns, deployment configuration and operational runbooks.',
    description: 'Code patterns, deployment configuration and operational runbooks for AI agent platforms. The examples are illustrative starting points: review and test them against your own bank\'s standards before use.',
    topics: ['Spring Boot', 'Python', 'Kubernetes', 'CI/CD', 'Monitoring'],
    sections: [
      { title: 'Getting started', chapters: '1-2', description: 'Set-up and architecture overview' },
      { title: 'Core implementation', chapters: '3-6', description: 'Spring Boot, pipelines, LLM integration' },
      { title: 'Safety and security', chapters: '7-10', description: 'Adversarial defence, privacy, kill switches' },
      { title: 'Integration', chapters: '11-14', description: 'MCP, routing, RAG, client side' },
      { title: 'Operations', chapters: '15-20', description: 'Testing, CI/CD, Kubernetes, monitoring' },
      { title: 'Complete examples', chapters: '21-23', description: 'Full implementations and lessons' },
    ],
  },
}

export const BOOK_LIST = Object.values(BOOKS)

export const VOLUME_STATUS: Record<string, { label: string, classes: string, description: string }> = {
  proposed: { label: 'Proposed', classes: 'bg-gray-100 text-gray-700 ring-gray-300', description: 'Looking for a jurisdiction editor and contributors.' },
  outline: { label: 'Outline', classes: 'bg-ink-50 text-ink-600 ring-ink-200', description: 'Chapter outline agreed; writing not started.' },
  draft: { label: 'Draft', classes: 'bg-gold-50 text-gold-700 ring-gold-300', description: 'Chapters written; not yet verified by practitioners.' },
  'in-review': { label: 'In review', classes: 'bg-amber-50 text-amber-800 ring-amber-300', description: 'Practitioner verification under way.' },
  verified: { label: 'Verified', classes: 'bg-emerald-50 text-emerald-800 ring-emerald-300', description: 'Every chapter verified against primary sources.' },
  published: { label: 'Published', classes: 'bg-ink text-white ring-ink', description: 'Released as a book edition.' },
}

export const CHAPTER_STATUS: Record<string, { label: string, classes: string, description: string }> = {
  unverified: { label: 'Unverified', classes: 'bg-gray-100 text-gray-700 ring-gray-300', description: 'No practitioner has yet checked this chapter against its primary sources.' },
  'in-review': { label: 'In review', classes: 'bg-amber-50 text-amber-800 ring-amber-300', description: 'A practitioner is checking this chapter against its primary sources.' },
  verified: { label: 'Verified', classes: 'bg-emerald-50 text-emerald-800 ring-emerald-300', description: 'Checked against the primary sources in its ledger, as at the date shown.' },
  'needs-update': { label: 'Needs update', classes: 'bg-red-50 text-red-800 ring-red-300', description: 'The law or guidance has moved since this chapter was checked.' },
}
