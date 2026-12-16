<script setup lang="ts">
import type { Exercise } from '~/data/quizzes'

const props = defineProps<{
  exercise: Exercise
}>()

interface CaseStudyOption {
  name: string
  pros: string[]
  cons: string[]
}

interface CaseStudyContent {
  scenario: string
  options?: CaseStudyOption[]
  questions?: string[]
  discussionPoints?: string[]
  task?: string
  evaluationCriteria?: string[]
  sampleStructure?: string
}

const content = computed(() => props.exercise.content as CaseStudyContent)

const showDiscussion = ref(false)
const userNotes = ref('')

function toggleDiscussion() {
  showDiscussion.value = !showDiscussion.value
}
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 border border-gray-200 dark:border-gray-700">
    <!-- Header -->
    <div class="mb-6">
      <div class="flex items-center justify-between mb-2">
        <span class="px-2 py-1 rounded-full text-xs font-medium bg-gold-100 text-gold-800 dark:bg-gold-900 dark:text-gold-200">
          Case Study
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

    <!-- Scenario -->
    <div class="mb-6 p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg border-l-4 border-ink-500">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-2">Scenario</h4>
      <p class="text-gray-700 dark:text-gray-300 whitespace-pre-line">{{ content.scenario }}</p>
    </div>

    <!-- Task (if provided) -->
    <div v-if="content.task" class="mb-6 p-4 bg-ink-50 dark:bg-ink-900/20 rounded-lg">
      <h4 class="font-semibold text-ink-900 dark:text-ink-100 mb-2">Your Task</h4>
      <p class="text-ink-800 dark:text-ink-200">{{ content.task }}</p>
    </div>

    <!-- Options (for multi-option case studies) -->
    <div v-if="content.options" class="mb-6">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-4">Options to Consider</h4>
      <div class="grid gap-4 md:grid-cols-1 lg:grid-cols-3">
        <div
          v-for="(option, index) in content.options"
          :key="index"
          class="p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg border border-gray-200 dark:border-gray-600"
        >
          <h5 class="font-semibold text-gray-900 dark:text-white mb-3">
            {{ option.name }}
          </h5>
          <div class="space-y-3">
            <div>
              <span class="text-xs font-medium text-green-600 dark:text-green-400 uppercase">Pros</span>
              <ul class="mt-1 space-y-1">
                <li
                  v-for="(pro, proIndex) in option.pros"
                  :key="proIndex"
                  class="text-sm text-gray-600 dark:text-gray-400 flex items-start gap-2"
                >
                  <span class="text-green-500 mt-0.5">+</span>
                  {{ pro }}
                </li>
              </ul>
            </div>
            <div>
              <span class="text-xs font-medium text-red-600 dark:text-red-400 uppercase">Cons</span>
              <ul class="mt-1 space-y-1">
                <li
                  v-for="(con, conIndex) in option.cons"
                  :key="conIndex"
                  class="text-sm text-gray-600 dark:text-gray-400 flex items-start gap-2"
                >
                  <span class="text-red-500 mt-0.5">-</span>
                  {{ con }}
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Evaluation Criteria -->
    <div v-if="content.evaluationCriteria" class="mb-6">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Evaluation Criteria</h4>
      <ul class="grid gap-2 md:grid-cols-2">
        <li
          v-for="(criterion, index) in content.evaluationCriteria"
          :key="index"
          class="flex items-start gap-2 text-gray-700 dark:text-gray-300"
        >
          <span class="text-ink-500 mt-1">•</span>
          {{ criterion }}
        </li>
      </ul>
    </div>

    <!-- Sample Structure -->
    <div v-if="content.sampleStructure" class="mb-6">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Sample Structure</h4>
      <pre class="p-4 bg-gray-900 text-gray-100 rounded-lg overflow-x-auto text-sm font-mono">{{ content.sampleStructure }}</pre>
    </div>

    <!-- Questions to Consider -->
    <div v-if="content.questions" class="mb-6">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Questions to Consider</h4>
      <ol class="space-y-2">
        <li
          v-for="(question, index) in content.questions"
          :key="index"
          class="flex items-start gap-3 text-gray-700 dark:text-gray-300"
        >
          <span class="flex-shrink-0 w-6 h-6 rounded-full bg-ink-100 dark:bg-ink-900 text-ink-600 dark:text-ink-400 text-sm flex items-center justify-center">
            {{ index + 1 }}
          </span>
          {{ question }}
        </li>
      </ol>
    </div>

    <!-- Notes Section -->
    <div class="mb-6">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Your Notes</h4>
      <textarea
        v-model="userNotes"
        placeholder="Write your analysis and answers here..."
        rows="6"
        class="w-full p-3 bg-gray-50 dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-lg text-gray-900 dark:text-white placeholder-gray-400 focus:ring-2 focus:ring-ink-500 focus:border-transparent"
      />
    </div>

    <!-- Discussion Points -->
    <div v-if="content.discussionPoints">
      <button
        @click="toggleDiscussion"
        class="flex items-center gap-2 text-ink-600 dark:text-ink-400 font-medium hover:underline"
      >
        <span>{{ showDiscussion ? 'Hide' : 'Show' }} Discussion Points</span>
        <svg
          :class="['w-4 h-4 transition-transform', showDiscussion ? 'rotate-180' : '']"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
        </svg>
      </button>

      <div v-if="showDiscussion" class="mt-4 p-4 bg-gold-50 dark:bg-gold-900/20 rounded-lg border border-gold-200 dark:border-gold-800">
        <h5 class="font-semibold text-gold-800 dark:text-gold-200 mb-3">Key Discussion Points</h5>
        <ul class="space-y-2">
          <li
            v-for="(point, index) in content.discussionPoints"
            :key="index"
            class="text-gold-700 dark:text-gold-300 flex items-start gap-2"
          >
            <span class="text-gold-500">→</span>
            {{ point }}
          </li>
        </ul>
      </div>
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
