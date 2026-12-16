<script setup lang="ts">
const props = defineProps<{ chapterId: string | null }>()
const list = computed(() => toolsForChapter(props.chapterId))
const open = ref(false)
</script>

<template>
  <section v-if="list.length" class="mt-12" aria-label="Tools for this chapter">
    <button
      class="flex items-center justify-between w-full p-4 card hover:border-gold transition-colors"
      :aria-expanded="open"
      @click="open = !open"
    >
      <div class="text-left">
        <h2 class="font-serif text-xl">Tools for this chapter</h2>
        <p class="text-sm text-gray-500">
          {{ list.length }} open-source tool{{ list.length > 1 ? 's' : '' }} and framework{{ list.length > 1 ? 's' : '' }} that help implement the controls discussed here
        </p>
      </div>
      <svg :class="['w-5 h-5 text-gray-400 transition-transform', open ? 'rotate-180' : '']" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
      </svg>
    </button>
    <div v-if="open" class="mt-4 space-y-4">
      <p class="text-sm text-gray-600">
        A listing is not an endorsement. Tools marked &ldquo;From the publisher&rdquo; are published by Esploro Group,
        which also publishes this book; they are shown alongside alternatives, and the book does not depend on them.
        <NuxtLink to="/tools" class="text-ink underline decoration-gold underline-offset-2 hover:text-gold-600">All tools</NuxtLink>.
      </p>
      <div class="grid gap-4 md:grid-cols-2">
        <ToolCard v-for="t in list" :key="t.id" :tool="t" compact />
      </div>
    </div>
  </section>
</template>
