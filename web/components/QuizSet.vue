<script setup lang="ts">
import type { QuizQuestion } from '~/data/quizzes'

const props = defineProps<{
  questions: QuizQuestion[]
  title?: string
}>()

const emit = defineEmits<{
  complete: [score: number, total: number, answers: Record<string, boolean>]
}>()

const currentIndex = ref(0)
const answers = ref<Record<string, boolean>>({})
const isComplete = ref(false)

const currentQuestion = computed(() => props.questions[currentIndex.value])
const score = computed(() => Object.values(answers.value).filter(Boolean).length)
const progress = computed(() => ((currentIndex.value + (isComplete.value ? 1 : 0)) / props.questions.length) * 100)

function handleAnswer(questionId: string, _selectedAnswer: number | boolean, isCorrect: boolean) {
  answers.value[questionId] = isCorrect
}

function nextQuestion() {
  if (currentIndex.value < props.questions.length - 1) {
    currentIndex.value++
  } else {
    isComplete.value = true
    emit('complete', score.value, props.questions.length, answers.value)
  }
}

function previousQuestion() {
  if (currentIndex.value > 0) {
    currentIndex.value--
  }
}

function restart() {
  currentIndex.value = 0
  answers.value = {}
  isComplete.value = false
}

const scorePercentage = computed(() => Math.round((score.value / props.questions.length) * 100))
const scoreMessage = computed(() => {
  if (scorePercentage.value >= 90) return 'Excellent! You have a strong understanding.'
  if (scorePercentage.value >= 70) return 'Good job! Review the topics you missed.'
  if (scorePercentage.value >= 50) return 'Fair result. Consider reviewing the chapter content.'
  return 'Keep studying! Review the chapter before retrying.'
})
</script>

<template>
  <div class="max-w-3xl mx-auto">
    <!-- Header -->
    <div class="mb-6">
      <h2 v-if="title" class="text-2xl font-bold text-gray-900 dark:text-white mb-2">
        {{ title }}
      </h2>

      <!-- Progress Bar -->
      <div class="flex items-center gap-4">
        <div class="flex-1 h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
          <div
            class="h-full bg-ink-600 transition-all duration-300"
            :style="{ width: `${progress}%` }"
          />
        </div>
        <span class="text-sm text-gray-600 dark:text-gray-400 min-w-[80px] text-right">
          {{ currentIndex + 1 }} / {{ questions.length }}
        </span>
      </div>
    </div>

    <!-- Quiz Content -->
    <div v-if="!isComplete">
      <Quiz
        :key="currentQuestion.id"
        :question="currentQuestion"
        @answer="handleAnswer"
      />

      <!-- Navigation -->
      <div class="flex justify-between mt-6">
        <button
          @click="previousQuestion"
          :disabled="currentIndex === 0"
          :class="[
            'px-4 py-2 rounded-lg font-medium transition-all',
            currentIndex === 0
              ? 'bg-gray-100 dark:bg-gray-800 text-gray-400 cursor-not-allowed'
              : 'bg-gray-200 dark:bg-gray-700 text-gray-700 dark:text-gray-200 hover:bg-gray-300 dark:hover:bg-gray-600'
          ]"
        >
          ← Previous
        </button>

        <button
          v-if="answers[currentQuestion.id] !== undefined"
          @click="nextQuestion"
          class="px-4 py-2 rounded-lg font-medium bg-ink-600 hover:bg-ink-700 text-white transition-all"
        >
          {{ currentIndex < questions.length - 1 ? 'Next →' : 'See Results' }}
        </button>
      </div>
    </div>

    <!-- Results -->
    <div v-else class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-8 border border-gray-200 dark:border-gray-700">
      <div class="text-center mb-8">
        <div :class="[
          'inline-flex items-center justify-center w-24 h-24 rounded-full text-3xl font-bold mb-4',
          scorePercentage >= 70
            ? 'bg-green-100 dark:bg-green-900/30 text-green-600 dark:text-green-400'
            : scorePercentage >= 50
            ? 'bg-gold-100 dark:bg-gold-900/30 text-gold-600 dark:text-gold-400'
            : 'bg-red-100 dark:bg-red-900/30 text-red-600 dark:text-red-400'
        ]">
          {{ scorePercentage }}%
        </div>
        <h3 class="text-2xl font-bold text-gray-900 dark:text-white mb-2">
          Quiz Complete!
        </h3>
        <p class="text-gray-600 dark:text-gray-400">
          You scored {{ score }} out of {{ questions.length }}
        </p>
        <p :class="[
          'mt-2 font-medium',
          scorePercentage >= 70 ? 'text-green-600 dark:text-green-400' : 'text-gold-600 dark:text-gold-400'
        ]">
          {{ scoreMessage }}
        </p>
      </div>

      <!-- Question Summary -->
      <div class="space-y-3 mb-8">
        <h4 class="font-semibold text-gray-900 dark:text-white">Question Summary</h4>
        <div
          v-for="(question, index) in questions"
          :key="question.id"
          class="flex items-center gap-3 p-3 rounded-lg bg-gray-50 dark:bg-gray-700/50"
        >
          <span :class="[
            'flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center text-sm font-medium text-white',
            answers[question.id] ? 'bg-green-500' : 'bg-red-500'
          ]">
            {{ answers[question.id] ? '✓' : '✗' }}
          </span>
          <span class="text-sm text-gray-700 dark:text-gray-300 line-clamp-1">
            {{ index + 1 }}. {{ question.question }}
          </span>
        </div>
      </div>

      <!-- Actions -->
      <div class="flex justify-center gap-4">
        <button
          @click="restart"
          class="px-6 py-3 rounded-lg font-medium bg-ink-600 hover:bg-ink-700 text-white transition-all"
        >
          Try Again
        </button>
      </div>
    </div>
  </div>
</template>
