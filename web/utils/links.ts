// Links into the GitHub repository. Issue form names match .github/ISSUE_TEMPLATE/*.yml.
export const REPO_URL = 'https://github.com/esploro-group/governed-by-design'

export type IssueForm =
  | 'chapter-verification'
  | 'errata'
  | 'practitioner-review'
  | 'case-study'
  | 'jurisdiction-editor'
  | 'jurisdiction-proposal'
  | 'tool-suggestion'

export function issueFormUrl(form: IssueForm, params: Record<string, string> = {}): string {
  const query = new URLSearchParams({ template: `${form}.yml`, ...params })
  return `${REPO_URL}/issues/new?${query.toString()}`
}

export function repoFileUrl(path: string): string {
  return `${REPO_URL}/blob/main/${path}`
}

export type BookId = 'governance' | 'architecture' | 'implementation'

// Chapter-id prefix for each book, as in series.yml.
export const BOOK_PREFIX: Record<BookId, string> = {
  governance: 'GOV',
  architecture: 'ARC',
  implementation: 'IMP',
}

// "GOV-4" style chapter id used by the verification ledger and issue forms.
export function chapterId(book: BookId, chapter: number): string | null {
  return chapter > 0 ? `${BOOK_PREFIX[book]}-${chapter}` : null
}
