<script setup lang="ts">
import type { Exercise } from '~/data/quizzes'

const props = defineProps<{
  exercise: Exercise
}>()

interface ReflectionQuestion {
  question: string
  hints: string[]
  goodAnswer: string
}

interface ReflectionContent {
  context: string
  questions: ReflectionQuestion[]
}

const content = computed(() => props.exercise.content as ReflectionContent)

const currentQuestionIndex = ref(0)
const userAnswers = ref<Record<number, string>>({})
const showHints = ref<Record<number, boolean>>({})
const showGoodAnswer = ref<Record<number, boolean>>({})

const currentQuestion = computed(() => content.value.questions[currentQuestionIndex.value])

function toggleHints(index: number) {
  showHints.value[index] = !showHints.value[index]
}

function toggleGoodAnswer(index: number) {
  showGoodAnswer.value[index] = !showGoodAnswer.value[index]
}

function goToQuestion(index: number) {
  currentQuestionIndex.value = index
}

const answeredCount = computed(() =>
  Object.values(userAnswers.value).filter(a => a.trim().length > 0).length
)
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 border border-gray-200 dark:border-gray-700">
    <!-- Header -->
    <div class="mb-6">
      <div class="flex items-center justify-between mb-2">
        <span class="px-2 py-1 rounded-full text-xs font-medium bg-ink-100 text-ink-800 dark:bg-ink-900 dark:text-ink-200">
          Reflection Exercise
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

    <!-- Context -->
    <div class="mb-6 p-4 bg-ink-50 dark:bg-ink-900/20 rounded-lg border-l-4 border-ink-500">
      <h4 class="font-semibold text-ink-900 dark:text-ink-100 mb-2">Context</h4>
      <p class="text-ink-800 dark:text-ink-200">{{ content.context }}</p>
    </div>

    <!-- Question Navigation -->
    <div class="mb-6 flex flex-wrap gap-2">
      <button
        v-for="(_, index) in content.questions"
        :key="index"
        @click="goToQuestion(index)"
        :class="[
          'px-3 py-1 rounded-full text-sm font-medium transition-all',
          currentQuestionIndex === index
            ? 'bg-ink-600 text-white'
            : userAnswers[index]?.trim()
            ? 'bg-green-100 dark:bg-green-900 text-green-700 dark:text-green-300'
            : 'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600'
        ]"
      >
        Question {{ index + 1 }}
      </button>
    </div>

    <!-- Current Question -->
    <div class="mb-6">
      <h4 class="text-lg font-semibold text-gray-900 dark:text-white mb-4">
        {{ currentQuestion.question }}
      </h4>

      <!-- Answer Input -->
      <textarea
        v-model="userAnswers[currentQuestionIndex]"
        placeholder="Write your answer here..."
        rows="6"
        class="w-full p-3 bg-gray-50 dark:bg-gray-700 border border-gray-200 dark:border-gray-600 rounded-lg text-gray-900 dark:text-white placeholder-gray-400 focus:ring-2 focus:ring-ink-500 focus:border-transparent"
      />

      <!-- Hints -->
      <div class="mt-4">
        <button
          @click="toggleHints(currentQuestionIndex)"
          class="flex items-center gap-2 text-ink-600 dark:text-ink-400 font-medium hover:underline"
        >
          <span>{{ showHints[currentQuestionIndex] ? 'Hide' : 'Show' }} Hints</span>
          <svg
            :class="['w-4 h-4 transition-transform', showHints[currentQuestionIndex] ? 'rotate-180' : '']"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        <div v-if="showHints[currentQuestionIndex]" class="mt-3 p-4 bg-gray-50 dark:bg-gray-700/50 rounded-lg">
          <ul class="space-y-2">
            <li
              v-for="(hint, index) in currentQuestion.hints"
              :key="index"
              class="text-gray-600 dark:text-gray-400 flex items-start gap-2"
            >
              <span class="text-ink-500">💡</span>
              {{ hint }}
            </li>
          </ul>
        </div>
      </div>

      <!-- Good Answer Example -->
      <div class="mt-4">
        <button
          @click="toggleGoodAnswer(currentQuestionIndex)"
          class="flex items-center gap-2 text-green-600 dark:text-green-400 font-medium hover:underline"
        >
          <span>{{ showGoodAnswer[currentQuestionIndex] ? 'Hide' : 'Show' }} Example Answer</span>
          <svg
            :class="['w-4 h-4 transition-transform', showGoodAnswer[currentQuestionIndex] ? 'rotate-180' : '']"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
          </svg>
        </button>

        <div v-if="showGoodAnswer[currentQuestionIndex]" class="mt-3 p-4 bg-green-50 dark:bg-green-900/20 rounded-lg border border-green-200 dark:border-green-800">
          <h5 class="font-semibold text-green-800 dark:text-green-200 mb-2">Example of a Good Answer</h5>
          <p class="text-green-700 dark:text-green-300">{{ currentQuestion.goodAnswer }}</p>
        </div>
      </div>
    </div>

    <!-- Navigation -->
    <div class="flex justify-between">
      <button
        @click="goToQuestion(currentQuestionIndex - 1)"
        :disabled="currentQuestionIndex === 0"
        :class="[
          'px-4 py-2 rounded-lg font-medium transition-all',
          currentQuestionIndex === 0
            ? 'bg-gray-100 dark:bg-gray-800 text-gray-400 cursor-not-allowed'
            : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-300 dark:hover:bg-gray-600'
        ]"
      >
        ← Previous
      </button>

      <span class="text-sm text-gray-500 dark:text-gray-400 self-center">
        {{ answeredCount }} / {{ content.questions.length }} answered
      </span>

      <button
        @click="goToQuestion(currentQuestionIndex + 1)"
        :disabled="currentQuestionIndex === content.questions.length - 1"
        :class="[
          'px-4 py-2 rounded-lg font-medium transition-all',
          currentQuestionIndex === content.questions.length - 1
            ? 'bg-gray-100 dark:bg-gray-800 text-gray-400 cursor-not-allowed'
            : 'bg-ink-600 hover:bg-ink-700 text-white'
        ]"
      >
        Next →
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
