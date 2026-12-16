<script setup lang="ts">
import type { Exercise } from '~/data/quizzes'

const props = defineProps<{
  exercise: Exercise
}>()

interface MatchingContent {
  scenarios: string[]
  patterns: string[]
  correctMatches: number[]
  explanations?: string[]
}

// Handle both old format (patterns) and new format (severityLevels)
const content = computed(() => {
  const c = props.exercise.content as any
  return {
    scenarios: c.scenarios,
    patterns: c.patterns || c.severityLevels,
    correctMatches: c.correctMatches,
    explanations: c.explanations
  } as MatchingContent
})

const userMatches = ref<Record<number, number | null>>({})
const hasChecked = ref(false)

// Initialize with null values
onMounted(() => {
  content.value.scenarios.forEach((_, index) => {
    userMatches.value[index] = null
  })
})

function selectMatch(scenarioIndex: number, patternIndex: number) {
  if (hasChecked.value) return
  userMatches.value[scenarioIndex] = patternIndex
}

function checkAnswers() {
  hasChecked.value = true
}

function reset() {
  content.value.scenarios.forEach((_, index) => {
    userMatches.value[index] = null
  })
  hasChecked.value = false
}

function isCorrect(scenarioIndex: number): boolean {
  return userMatches.value[scenarioIndex] === content.value.correctMatches[scenarioIndex]
}

const allAnswered = computed(() =>
  content.value.scenarios.every((_, index) => userMatches.value[index] !== null)
)

const score = computed(() =>
  content.value.scenarios.filter((_, index) => isCorrect(index)).length
)
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 border border-gray-200 dark:border-gray-700">
    <!-- Header -->
    <div class="mb-6">
      <div class="flex items-center justify-between mb-2">
        <span class="px-2 py-1 rounded-full text-xs font-medium bg-teal-100 text-teal-800 dark:bg-teal-900 dark:text-teal-200">
          Matching Exercise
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

    <!-- Instructions -->
    <div class="mb-6 p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
      <p class="text-gray-700 dark:text-gray-300">
        Match each scenario on the left with the most appropriate option on the right by clicking on a scenario and then clicking on its match.
      </p>
    </div>

    <!-- Matching Interface -->
    <div class="grid md:grid-cols-2 gap-6">
      <!-- Scenarios Column -->
      <div>
        <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Scenarios</h4>
        <div class="space-y-3">
          <div
            v-for="(scenario, index) in content.scenarios"
            :key="index"
            :class="[
              'p-4 rounded-lg border-2 transition-all',
              hasChecked
                ? isCorrect(index)
                  ? 'border-green-500 bg-green-50 dark:bg-green-900/30'
                  : 'border-red-500 bg-red-50 dark:bg-red-900/30'
                : userMatches[index] !== null
                ? 'border-ink-500 bg-ink-50 dark:bg-ink-900/30'
                : 'border-gray-200 dark:border-gray-600'
            ]"
          >
            <div class="flex items-start gap-3">
              <span class="flex-shrink-0 w-6 h-6 rounded-full bg-gray-200 dark:bg-gray-600 text-gray-700 dark:text-gray-200 text-sm flex items-center justify-center">
                {{ index + 1 }}
              </span>
              <div class="flex-1">
                <p class="text-gray-700 dark:text-gray-300 text-sm">{{ scenario }}</p>
                <div v-if="userMatches[index] !== null" class="mt-2">
                  <span :class="[
                    'inline-flex items-center gap-1 px-2 py-1 rounded text-xs font-medium',
                    hasChecked && isCorrect(index)
                      ? 'bg-green-100 dark:bg-green-800 text-green-700 dark:text-green-200'
                      : hasChecked
                      ? 'bg-red-100 dark:bg-red-800 text-red-700 dark:text-red-200'
                      : 'bg-ink-100 dark:bg-ink-800 text-ink-700 dark:text-ink-200'
                  ]">
                    → {{ String.fromCharCode(65 + (userMatches[index] ?? 0)) }}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Patterns Column -->
      <div>
        <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Options</h4>
        <div class="space-y-3">
          <button
            v-for="(pattern, index) in content.patterns"
            :key="index"
            @click="!hasChecked && selectMatch(
              content.scenarios.findIndex((_, i) => userMatches[i] === null) !== -1
                ? content.scenarios.findIndex((_, i) => userMatches[i] === null)
                : 0,
              index
            )"
            :disabled="hasChecked"
            :class="[
              'w-full text-left p-4 rounded-lg border-2 transition-all',
              hasChecked
                ? 'cursor-default border-gray-200 dark:border-gray-600'
                : 'cursor-pointer border-gray-200 dark:border-gray-600 hover:border-ink-400 dark:hover:border-ink-500'
            ]"
          >
            <div class="flex items-start gap-3">
              <span class="flex-shrink-0 w-6 h-6 rounded-full bg-gray-200 dark:bg-gray-600 text-gray-700 dark:text-gray-200 text-sm flex items-center justify-center">
                {{ String.fromCharCode(65 + index) }}
              </span>
              <p class="text-gray-700 dark:text-gray-300 text-sm">{{ pattern }}</p>
            </div>
          </button>
        </div>
      </div>
    </div>

    <!-- Quick Match Selector -->
    <div v-if="!hasChecked" class="mt-6 p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
      <h4 class="font-semibold text-gray-900 dark:text-white mb-3">Quick Match</h4>
      <div class="grid grid-cols-1 gap-3">
        <div v-for="(scenario, sIndex) in content.scenarios" :key="sIndex" class="flex items-center gap-3">
          <span class="text-sm text-gray-600 dark:text-gray-400 w-8">{{ sIndex + 1 }}.</span>
          <select
            :value="userMatches[sIndex]"
            @change="(e) => userMatches[sIndex] = parseInt((e.target as HTMLSelectElement).value)"
            class="flex-1 p-2 bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-600 rounded text-gray-900 dark:text-white text-sm"
          >
            <option :value="null">Select a match...</option>
            <option v-for="(_, pIndex) in content.patterns" :key="pIndex" :value="pIndex">
              {{ String.fromCharCode(65 + pIndex) }}
            </option>
          </select>
        </div>
      </div>
    </div>

    <!-- Check Button -->
    <div v-if="!hasChecked" class="mt-6">
      <button
        @click="checkAnswers"
        :disabled="!allAnswered"
        :class="[
          'w-full py-3 px-4 rounded-lg font-medium transition-all',
          allAnswered
            ? 'bg-teal-600 hover:bg-teal-700 text-white'
            : 'bg-gray-200 dark:bg-gray-700 text-gray-500 dark:text-gray-400 cursor-not-allowed'
        ]"
      >
        Check Answers
      </button>
    </div>

    <!-- Results -->
    <div v-if="hasChecked" class="mt-6">
      <div :class="[
        'p-4 rounded-lg mb-4',
        score === content.scenarios.length
          ? 'bg-green-50 dark:bg-green-900/30 border border-green-200 dark:border-green-800'
          : 'bg-gold-50 dark:bg-gold-900/30 border border-gold-200 dark:border-gold-800'
      ]">
        <div class="flex items-center gap-2 mb-2">
          <span :class="[
            'font-semibold',
            score === content.scenarios.length ? 'text-green-600 dark:text-green-400' : 'text-gold-600 dark:text-gold-400'
          ]">
            {{ score === content.scenarios.length ? '✓ Perfect Score!' : `Score: ${score} / ${content.scenarios.length}` }}
          </span>
        </div>
      </div>

      <!-- Explanations -->
      <div v-if="content.explanations" class="space-y-3">
        <h4 class="font-semibold text-gray-900 dark:text-white">Explanations</h4>
        <div
          v-for="(explanation, index) in content.explanations"
          :key="index"
          class="p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg"
        >
          <div class="flex items-center gap-2 mb-1">
            <span class="font-medium text-gray-900 dark:text-white">
              {{ index + 1 }} → {{ String.fromCharCode(65 + content.correctMatches[index]) }}
            </span>
            <span v-if="isCorrect(index)" class="text-green-500 text-sm">✓</span>
            <span v-else class="text-red-500 text-sm">✗</span>
          </div>
          <p class="text-sm text-gray-600 dark:text-gray-400">{{ explanation }}</p>
        </div>
      </div>

      <button
        @click="reset"
        class="mt-4 px-4 py-2 rounded-lg font-medium bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-300 dark:hover:bg-gray-600 transition-all"
      >
        Try Again
      </button>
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
