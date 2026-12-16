import ledger from '~/data/verification.json'

export interface LedgerSource { id?: string, title: string, url?: string, version?: string }
export interface LedgerVerifier { github?: string, name?: string, credit_as?: string | null, role?: string, date?: string, notes?: string }
export interface LedgerEntry {
  chapter: string
  book: string | null
  title: string | null
  status: 'unverified' | 'in-review' | 'verified' | 'needs-update'
  law_as_at: string | null
  sources: LedgerSource[]
  claims_to_check: string[]
  verified_by: LedgerVerifier[]
  open_issues: number[]
  file: string
}

const volumes = (ledger as { volumes: Record<string, Record<string, LedgerEntry>> }).volumes

// Ledger entry for a chapter id such as "GOV-4", or null if the ledger has none.
export function useVerification(id: string | null, volume = 'uk'): LedgerEntry | null {
  if (!id) return null
  return volumes[volume]?.[id] ?? null
}
