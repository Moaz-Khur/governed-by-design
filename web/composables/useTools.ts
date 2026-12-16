import data from '~/data/tools.json'

export interface ToolChapter { book: BookId, number: number, title: string, path: string }
export interface Tool {
  id: string
  name: string
  url: string
  licence: string
  maintainer: string
  esploro: boolean
  category: string
  what: string
  controls: string[]
  chapters: string[]
  books: BookId[]
  status: string
  as_at: string
}
interface ToolsData {
  as_at: string
  controls: Record<string, string>
  categories: { id: string, label: string }[]
  chapters: Record<string, ToolChapter>
  tools: Tool[]
}

const tools = data as unknown as ToolsData

// Wording used wherever an Esploro Group tool is shown.
export const PUBLISHER_NOTE = 'Published by Esploro Group, which also publishes this book. The book does not depend on it.'

export function useTools(): ToolsData {
  return tools
}

// Tools named for one chapter ("GOV-4"): others first, Esploro tools after, each by name.
export function toolsForChapter(id: string | null): Tool[] {
  if (!id) return []
  return tools.tools
    .filter(t => t.chapters.includes(id))
    .sort((a, b) => Number(a.esploro) - Number(b.esploro) || a.name.localeCompare(b.name))
}
