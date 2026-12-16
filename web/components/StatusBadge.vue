<script setup lang="ts">
const props = withDefaults(defineProps<{
  status: string
  kind?: 'chapter' | 'volume'
}>(), { kind: 'chapter' })

const info = computed(() => {
  const table = props.kind === 'volume' ? VOLUME_STATUS : CHAPTER_STATUS
  return table[props.status] ?? { label: props.status, classes: 'bg-gray-100 text-gray-700 ring-gray-300', description: '' }
})
</script>

<template>
  <span
    class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ring-inset"
    :class="info.classes"
    :title="info.description"
  >
    <span class="h-1.5 w-1.5 rounded-full bg-current" aria-hidden="true" />
    {{ info.label }}
  </span>
</template>
