<script setup lang="ts">
import type { Exercise } from '~/data/quizzes'

const props = defineProps<{
  exercise: Exercise
}>()

const emit = defineEmits<{
  progress: [exerciseId: string, completedItems: number, totalItems: number]
}>()

interface ChecklistSection {
  title: string
  items: string[]
}

const sections = computed(() => props.exercise.content.sections as ChecklistSection[])
const totalItems = computed(() => sections.value.reduce((sum, s) => sum + s.items.length, 0))

// Track checked state for each item
const checkedItems = ref<Record<string, boolean>>({})

function getItemKey(sectionIndex: number, itemIndex: number) {
  return `${sectionIndex}-${itemIndex}`
}

function toggleItem(sectionIndex: number, itemIndex: number) {
  const key = getItemKey(sectionIndex, itemIndex)
  checkedItems.value[key] = !checkedItems.value[key]

  const completed = Object.values(checkedItems.value).filter(Boolean).length
  emit('progress', props.exercise.id, completed, totalItems.value)
}

function isChecked(sectionIndex: number, itemIndex: number) {
  return checkedItems.value[getItemKey(sectionIndex, itemIndex)] || false
}

const completedCount = computed(() => Object.values(checkedItems.value).filter(Boolean).length)
const progress = computed(() => (completedCount.value / totalItems.value) * 100)
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 border border-gray-200 dark:border-gray-700">
    <!-- Header -->
    <div class="mb-6">
      <div class="flex items-center justify-between mb-2">
        <span class="px-2 py-1 rounded-full text-xs font-medium bg-gold-100 text-gold-800 dark:bg-gold-900 dark:text-gold-200">
          Checklist Exercise
        </span>
        <span class="text-sm text-gray-500 dark:text-gray-400">
          Chapter {{ exercise.id.split('-')[0].toUpperCase() }}-{{ exercise.chapter }}
        </span>
      </div>
      <h3 class="text-xl font-bold text-gray-900 dark:text-white mb-2">
        {{ exercise.title }}
      </h3>
      <p class="text-gray-600 dark:text-gray-400">
        {{ exercise.description }}
      </p>
    </div>

    <!-- Progress Bar -->
    <div class="mb-6">
      <div class="flex items-center justify-between text-sm mb-1">
        <span class="text-gray-600 dark:text-gray-400">Progress</span>
        <span class="font-medium text-gray-900 dark:text-white">
          {{ completedCount }} / {{ totalItems }} items
        </span>
      </div>
      <div class="h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
        <div
          class="h-full bg-green-500 transition-all duration-300"
          :style="{ width: `${progress}%` }"
        />
      </div>
    </div>

    <!-- Checklist Sections -->
    <div class="space-y-6">
      <div v-for="(section, sectionIndex) in sections" :key="sectionIndex">
        <h4 class="font-semibold text-gray-900 dark:text-white mb-3 flex items-center gap-2">
          <span class="w-6 h-6 rounded bg-ink-100 dark:bg-ink-900 text-ink-600 dark:text-ink-400 text-sm flex items-center justify-center">
            {{ sectionIndex + 1 }}
          </span>
          {{ section.title }}
        </h4>
        <ul class="space-y-2">
          <li
            v-for="(item, itemIndex) in section.items"
            :key="itemIndex"
            class="flex items-start gap-3"
          >
            <button
              @click="toggleItem(sectionIndex, itemIndex)"
              :class="[
                'flex-shrink-0 w-5 h-5 mt-0.5 rounded border-2 transition-all duration-200 flex items-center justify-center',
                isChecked(sectionIndex, itemIndex)
                  ? 'bg-green-500 border-green-500 text-white'
                  : 'border-gray-300 dark:border-gray-600 hover:border-green-400'
              ]"
            >
              <svg v-if="isChecked(sectionIndex, itemIndex)" class="w-3 h-3" fill="currentColor" viewBox="0 0 20 20">
                <path fill-rule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clip-rule="evenodd" />
              </svg>
            </button>
            <span :class="[
              'text-gray-700 dark:text-gray-300 transition-all duration-200',
              isChecked(sectionIndex, itemIndex) ? 'line-through text-gray-400 dark:text-gray-500' : ''
            ]">
              {{ item }}
            </span>
          </li>
        </ul>
      </div>
    </div>

    <!-- Completion Message -->
    <div v-if="completedCount === totalItems" class="mt-6 p-4 bg-green-50 dark:bg-green-900/30 rounded-lg border border-green-200 dark:border-green-800">
      <p class="text-green-700 dark:text-green-300 font-medium">
        ✓ Checklist complete! All items have been reviewed.
      </p>
    </div>

    <!-- Tags -->
    <div v-if="exercise.tags.length > 0" class="mt-6 flex flex-wrap gap-2">
      <span
        v-for="tag in exercise.tags"
        :key="tag"
        class="px-2 py-1 rounded text-xs bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300"
      >
        #{{ tag }}
      </span>
    </div>
  </div>
</template>
