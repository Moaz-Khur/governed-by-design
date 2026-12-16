<script setup lang="ts">
const props = defineProps<{ tool: Tool, compact?: boolean }>()
const { controls, chapters, categories } = useTools()
const category = computed(() => categories.find(c => c.id === props.tool.category)?.label ?? props.tool.category)
</script>

<template>
  <article class="card p-5 flex flex-col gap-2">
    <div class="flex flex-wrap items-baseline gap-x-3 gap-y-1">
      <h3 class="font-sans font-semibold text-lg text-ink-900">
        <a :href="tool.url" target="_blank" rel="noopener" class="hover:text-gold-600 underline decoration-gold/50 underline-offset-2">{{ tool.name }}</a>
      </h3>
      <span
        v-if="tool.esploro"
        class="inline-flex items-center rounded-full bg-gold-50 px-2 py-0.5 text-xs font-medium text-gold-700 ring-1 ring-gold-300"
        :title="PUBLISHER_NOTE"
      >From the publisher</span>
      <span class="text-xs text-gray-500">{{ tool.licence }}</span>
    </div>
    <p class="text-sm text-gray-700">{{ tool.what }}</p>
    <p class="text-xs text-gray-500"><span class="font-medium text-gray-600">Status:</span> {{ tool.status }}</p>
    <p v-if="tool.esploro" class="text-xs text-gold-700">{{ PUBLISHER_NOTE }}</p>
    <template v-if="!compact">
      <p class="text-xs text-gray-500">
        <span class="font-medium text-gray-600">{{ category }}</span>
        &middot; {{ tool.maintainer }}
      </p>
      <p class="text-xs text-gray-600">
        <span class="font-medium">Helps with:</span>
        {{ tool.controls.map(c => controls[c] ?? c).join('; ') }}
      </p>
      <div class="flex flex-wrap gap-2 pt-1">
        <NuxtLink
          v-for="c in tool.chapters"
          :key="c"
          :to="chapters[c]?.path"
          :title="chapters[c]?.title"
          class="book-badge hover:ring-1 hover:ring-gold"
          :class="`book-badge-${chapters[c]?.book}`"
        >{{ c }}<span class="sr-only">: {{ chapters[c]?.title }}</span></NuxtLink>
      </div>
    </template>
  </article>
</template>
