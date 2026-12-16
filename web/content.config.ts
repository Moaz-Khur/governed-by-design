import { defineCollection, defineContentConfig, z } from '@nuxt/content'

// Chapters are generated from the LaTeX sources by ../scripts/latex-to-content.py
// into content/<governance|architecture|implementation>/<chapter>.md. They are not committed.
export default defineContentConfig({
  collections: {
    chapters: defineCollection({
      type: 'page',
      source: '**/*.md',
      schema: z.object({
        book: z.enum(['governance', 'architecture', 'implementation']),
        chapter: z.number(),
        readingTime: z.number().optional(),
      }),
    }),
  },
})
