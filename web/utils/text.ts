// Tidy LaTeX leftovers in converted front matter (descriptions are taken verbatim
// from the source and may still contain ``quotes'' and --- dashes).
export function tidyLatex(text: string | undefined | null): string {
  if (!text) return ''
  return text
    .replace(/``(.*?)''/g, '“$1”')
    .replace(/`(.*?)'/g, '‘$1’')
    .replace(/---/g, '—')
    .replace(/--/g, '–')
    .replace(/^In 60 seconds:\s*/i, '')
}
