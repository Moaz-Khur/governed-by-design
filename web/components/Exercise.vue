<script setup lang="ts">
import type { Exercise } from '~/data/quizzes'

const props = defineProps<{
  exercise: Exercise
}>()

const componentMap = {
  'checklist': resolveComponent('ExerciseChecklist'),
  'case-study': resolveComponent('ExerciseCaseStudy'),
  'reflection': resolveComponent('ExerciseReflection'),
  'matching': resolveComponent('ExerciseMatching')
}

const exerciseComponent = computed(() => componentMap[props.exercise.type])
</script>

<template>
  <component :is="exerciseComponent" :exercise="exercise" />
</template>
