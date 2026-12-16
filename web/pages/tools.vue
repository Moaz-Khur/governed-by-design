<script setup lang="ts">
const { tools, categories, as_at } = useTools()

const route = useRoute()
const router = useRouter()
const category = ref<string>(typeof route.query.category === 'string' ? route.query.category : '')
const book = ref<string>(typeof route.query.book === 'string' ? route.query.book : '')

watch([category, book], ([c, b]) => {
  const query: Record<string, string> = {}
  if (c) query.category = c
  if (b) query.book = b
  router.replace({ query })
})

const usedCategories = computed(() => categories.filter(c => tools.some(t => t.category === c.id)))

const filtered = computed(() =>
  tools
    .filter(t => !category.value || t.category === category.value)
    .filter(t => !book.value || t.books.includes(book.value as BookId))
    .sort((a, b) => Number(a.esploro) - Number(b.esploro) || a.name.localeCompare(b.name)),
)

const grouped = computed(() =>
  usedCategories.value
    .map(c => ({ ...c, tools: filtered.value.filter(t => t.category === c.id) }))
    .filter(g => g.tools.length),
)

const suggestUrl = issueFormUrl('tool-suggestion')
const asAt = computed(() => {
  const [y, m] = as_at.split('-')
  const months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
  return m ? `${months[Number(m) - 1]} ${y}` : as_at
})

useHead({ title: 'Tools | Governed by Design' })
</script>

<template>
  <div>
    <section class="bg-ink text-white py-14">
      <div class="container-page">
        <p class="eyebrow text-gold-300 mb-3">Tools and open-source projects</p>
        <h1 class="text-4xl md:text-5xl font-semibold text-white mb-4">Tools</h1>
        <p class="text-ink-100 max-w-3xl">
          Open-source tools, protocols and published frameworks that help implement the controls in the books,
          with the chapters where each one comes up. They were chosen for their fit to the chapters, not their
          popularity. A listing is not an endorsement: check licence, maturity and support against your own
          standards. Licences and status are as at {{ asAt }}.
        </p>
        <p class="text-ink-100 max-w-3xl mt-3">
          Esploro Group publishes some of these tools; they are marked &ldquo;From the publisher&rdquo;, and the book
          does not depend on them.
        </p>
      </div>
    </section>

    <section class="py-10">
      <div class="container-page">
        <div class="card p-4 sm:p-5 mb-8 flex flex-wrap items-end gap-4">
          <label class="flex flex-col gap-1 text-sm">
            <span class="font-medium text-ink-900">Category</span>
            <select v-model="category" class="search-input py-1.5">
              <option value="">All categories</option>
              <option v-for="c in usedCategories" :key="c.id" :value="c.id">{{ c.label }}</option>
            </select>
          </label>
          <label class="flex flex-col gap-1 text-sm">
            <span class="font-medium text-ink-900">Book</span>
            <select v-model="book" class="search-input py-1.5">
              <option value="">All books</option>
              <option v-for="b in BOOK_LIST" :key="b.id" :value="b.id">{{ b.title }}</option>
            </select>
          </label>
          <p class="text-sm text-gray-500 sm:ml-auto" aria-live="polite">
            {{ filtered.length }} of {{ tools.length }} tools
          </p>
        </div>

        <div v-for="g in grouped" :key="g.id" class="mb-10">
          <h2 class="text-2xl mb-4">{{ g.label }}</h2>
          <div class="grid gap-4 md:grid-cols-2">
            <ToolCard v-for="t in g.tools" :key="t.id" :tool="t" />
          </div>
        </div>
        <p v-if="!filtered.length" class="text-gray-600">No tools match these filters.</p>

        <div class="card p-5 mt-6">
          <h2 class="font-serif text-xl mb-1">Know a tool that belongs here?</h2>
          <p class="text-sm text-gray-600 mb-3">
            Suggest it, or a correction, with the issue form. Say whether you are affiliated with the tool;
            affiliation does not rule a suggestion out. The list is kept in
            <a :href="repoFileUrl('tools.yml')" target="_blank" rel="noopener" class="underline">tools.yml</a>.
          </p>
          <a :href="suggestUrl" target="_blank" rel="noopener" class="btn-primary">Suggest a tool</a>
        </div>
      </div>
    </section>
  </div>
</template>
