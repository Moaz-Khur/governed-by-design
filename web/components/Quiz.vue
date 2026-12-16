<script setup lang="ts">
import type { QuizQuestion } from '~/data/quizzes'

const props = defineProps<{
  question: QuizQuestion
  showResult?: boolean
}>()

const emit = defineEmits<{
  answer: [questionId: string, selectedAnswer: number | boolean, isCorrect: boolean]
}>()

const selectedAnswer = ref<number | boolean | null>(null)
const hasAnswered = ref(false)
const isCorrect = ref(false)

const difficultyColors = {
  beginner: 'bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-200',
  intermediate: 'bg-gold-100 text-gold-800 dark:bg-gold-900 dark:text-gold-200',
  advanced: 'bg-red-100 text-red-800 dark:bg-red-900 dark:text-red-200'
}

const typeLabels = {
  'multiple-choice': 'Multiple Choice',
  'true-false': 'True or False',
  'scenario': 'Scenario'
}

function selectOption(index: number) {
  if (hasAnswered.value) return
  selectedAnswer.value = index
}

function selectTrueFalse(value: boolean) {
  if (hasAnswered.value) return
  selectedAnswer.value = value
}

function submitAnswer() {
  if (selectedAnswer.value === null) return

  hasAnswered.value = true

  if (props.question.type === 'true-false') {
    isCorrect.value = selectedAnswer.value === props.question.correctAnswer
  } else {
    isCorrect.value = selectedAnswer.value === props.question.correctAnswer
  }

  emit('answer', props.question.id, selectedAnswer.value, isCorrect.value)
}

function reset() {
  selectedAnswer.value = null
  hasAnswered.value = false
  isCorrect.value = false
}

// Expose reset method for parent components
defineExpose({ reset })
</script>

<template>
  <div class="bg-white dark:bg-gray-800 rounded-lg shadow-md p-6 border border-gray-200 dark:border-gray-700">
    <!-- Header -->
    <div class="flex items-center justify-between mb-4">
      <div class="flex items-center gap-2">
        <span :class="['px-2 py-1 rounded-full text-xs font-medium', difficultyColors[question.difficulty]]">
          {{ question.difficulty }}
        </span>
        <span class="px-2 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-800 dark:bg-gray-700 dark:text-gray-200">
          {{ typeLabels[question.type] }}
        </span>
      </div>
      <span class="text-sm text-gray-500 dark:text-gray-400">
        Chapter {{ question.id.split('-')[0].toUpperCase() }}-{{ question.chapter }}
      </span>
    </div>

    <!-- Question -->
    <h3 class="font-sans text-lg font-semibold text-gray-900 dark:text-white mb-4">
      {{ question.question }}
    </h3>

    <!-- Multiple Choice / Scenario Options -->
    <div v-if="question.type === 'multiple-choice' || question.type === 'scenario'" class="space-y-3">
      <button
        v-for="(option, index) in question.options"
        :key="index"
        @click="selectOption(index)"
        :disabled="hasAnswered"
        :class="[
          'w-full text-left p-4 rounded-lg border-2 transition-all duration-200',
          hasAnswered && index === question.correctAnswer
            ? 'border-green-500 bg-green-50 dark:bg-green-900/30'
            : hasAnswered && index === selectedAnswer && !isCorrect
            ? 'border-red-500 bg-red-50 dark:bg-red-900/30'
            : selectedAnswer === index
            ? 'border-ink-500 bg-ink-50 dark:bg-ink-900/30'
            : 'border-gray-200 dark:border-gray-600 hover:border-gray-300 dark:hover:border-gray-500',
          hasAnswered ? 'cursor-default' : 'cursor-pointer'
        ]"
      >
        <div class="flex items-start gap-3">
          <span :class="[
            'flex-shrink-0 w-6 h-6 rounded-full flex items-center justify-center text-sm font-medium',
            hasAnswered && index === question.correctAnswer
              ? 'bg-green-500 text-white'
              : hasAnswered && index === selectedAnswer && !isCorrect
              ? 'bg-red-500 text-white'
              : selectedAnswer === index
              ? 'bg-ink-500 text-white'
              : 'bg-gray-200 dark:bg-gray-600 text-gray-700 dark:text-gray-200'
          ]">
            {{ String.fromCharCode(65 + index) }}
          </span>
          <span class="text-gray-700 dark:text-gray-200">{{ option }}</span>
        </div>
      </button>
    </div>

    <!-- True/False Options -->
    <div v-else-if="question.type === 'true-false'" class="flex gap-4">
      <button
        @click="selectTrueFalse(true)"
        :disabled="hasAnswered"
        :class="[
          'flex-1 p-4 rounded-lg border-2 transition-all duration-200 font-medium',
          hasAnswered && question.correctAnswer === true
            ? 'border-green-500 bg-green-50 dark:bg-green-900/30 text-green-700 dark:text-green-200'
            : hasAnswered && selectedAnswer === true && !isCorrect
            ? 'border-red-500 bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-200'
            : selectedAnswer === true
            ? 'border-ink-500 bg-ink-50 dark:bg-ink-900/30 text-ink-700 dark:text-ink-200'
            : 'border-gray-200 dark:border-gray-600 hover:border-gray-300 dark:hover:border-gray-500 text-gray-700 dark:text-gray-200',
          hasAnswered ? 'cursor-default' : 'cursor-pointer'
        ]"
      >
        True
      </button>
      <button
        @click="selectTrueFalse(false)"
        :disabled="hasAnswered"
        :class="[
          'flex-1 p-4 rounded-lg border-2 transition-all duration-200 font-medium',
          hasAnswered && question.correctAnswer === false
            ? 'border-green-500 bg-green-50 dark:bg-green-900/30 text-green-700 dark:text-green-200'
            : hasAnswered && selectedAnswer === false && !isCorrect
            ? 'border-red-500 bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-200'
            : selectedAnswer === false
            ? 'border-ink-500 bg-ink-50 dark:bg-ink-900/30 text-ink-700 dark:text-ink-200'
            : 'border-gray-200 dark:border-gray-600 hover:border-gray-300 dark:hover:border-gray-500 text-gray-700 dark:text-gray-200',
          hasAnswered ? 'cursor-default' : 'cursor-pointer'
        ]"
      >
        False
      </button>
    </div>

    <!-- Submit Button -->
    <div v-if="!hasAnswered" class="mt-6">
      <button
        @click="submitAnswer"
        :disabled="selectedAnswer === null"
        :class="[
          'w-full py-3 px-4 rounded-lg font-medium transition-all duration-200',
          selectedAnswer !== null
            ? 'bg-ink-600 hover:bg-ink-700 text-white'
            : 'bg-gray-200 dark:bg-gray-700 text-gray-500 dark:text-gray-400 cursor-not-allowed'
        ]"
      >
        Submit Answer
      </button>
    </div>

    <!-- Result -->
    <div v-if="hasAnswered" class="mt-6">
      <div :class="[
        'p-4 rounded-lg',
        isCorrect
          ? 'bg-green-50 dark:bg-green-900/30 border border-green-200 dark:border-green-800'
          : 'bg-red-50 dark:bg-red-900/30 border border-red-200 dark:border-red-800'
      ]">
        <div class="flex items-center gap-2 mb-2">
          <span v-if="isCorrect" class="text-green-600 dark:text-green-400 font-semibold">
            ✓ Correct!
          </span>
          <span v-else class="text-red-600 dark:text-red-400 font-semibold">
            ✗ Incorrect
          </span>
        </div>
        <p class="text-gray-700 dark:text-gray-300 text-sm">
          {{ question.explanation }}
        </p>
      </div>
    </div>

    <!-- Tags -->
    <div v-if="question.tags.length > 0" class="mt-4 flex flex-wrap gap-2">
      <span
        v-for="tag in question.tags"
        :key="tag"
        class="px-2 py-1 rounded text-xs bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-300"
      >
        #{{ tag }}
      </span>
    </div>
  </div>
</template>
