// Central export for all quiz and exercise data
import type { BookId } from '~/utils/links'

export type { QuizQuestion, Exercise } from './governance'

import { governanceQuizzes, governanceExercises } from './governance'
import { architectureQuizzes, architectureExercises } from './architecture'
import { implementationQuizzes, implementationExercises } from './implementation'

export const allQuizzes = {
  governance: governanceQuizzes,
  architecture: architectureQuizzes,
  implementation: implementationQuizzes
}

export const allExercises = {
  governance: governanceExercises,
  architecture: architectureExercises,
  implementation: implementationExercises
}

export function getQuizzesByBook(book: BookId) {
  return allQuizzes[book]
}

export function getExercisesByBook(book: BookId) {
  return allExercises[book]
}

export function getQuizzesByChapter(book: BookId, chapter: number) {
  return allQuizzes[book].filter(q => q.chapter === chapter)
}

export function getExercisesByChapter(book: BookId, chapter: number) {
  return allExercises[book].filter(e => e.chapter === chapter)
}

export function getQuizById(id: string) {
  for (const book of Object.values(allQuizzes)) {
    const quiz = book.find(q => q.id === id)
    if (quiz) return quiz
  }
  return null
}

export function getExerciseById(id: string) {
  for (const book of Object.values(allExercises)) {
    const exercise = book.find(e => e.id === id)
    if (exercise) return exercise
  }
  return null
}

// Statistics
export function getQuizStats() {
  return {
    total: governanceQuizzes.length + architectureQuizzes.length + implementationQuizzes.length,
    byBook: {
      governance: governanceQuizzes.length,
      architecture: architectureQuizzes.length,
      implementation: implementationQuizzes.length
    },
    byDifficulty: {
      beginner: [...governanceQuizzes, ...architectureQuizzes, ...implementationQuizzes].filter(q => q.difficulty === 'beginner').length,
      intermediate: [...governanceQuizzes, ...architectureQuizzes, ...implementationQuizzes].filter(q => q.difficulty === 'intermediate').length,
      advanced: [...governanceQuizzes, ...architectureQuizzes, ...implementationQuizzes].filter(q => q.difficulty === 'advanced').length
    },
    byType: {
      'multiple-choice': [...governanceQuizzes, ...architectureQuizzes, ...implementationQuizzes].filter(q => q.type === 'multiple-choice').length,
      'true-false': [...governanceQuizzes, ...architectureQuizzes, ...implementationQuizzes].filter(q => q.type === 'true-false').length,
      'scenario': [...governanceQuizzes, ...architectureQuizzes, ...implementationQuizzes].filter(q => q.type === 'scenario').length
    }
  }
}

export function getExerciseStats() {
  return {
    total: governanceExercises.length + architectureExercises.length + implementationExercises.length,
    byBook: {
      governance: governanceExercises.length,
      architecture: architectureExercises.length,
      implementation: implementationExercises.length
    },
    byType: {
      'checklist': [...governanceExercises, ...architectureExercises, ...implementationExercises].filter(e => e.type === 'checklist').length,
      'case-study': [...governanceExercises, ...architectureExercises, ...implementationExercises].filter(e => e.type === 'case-study').length,
      'reflection': [...governanceExercises, ...architectureExercises, ...implementationExercises].filter(e => e.type === 'reflection').length,
      'matching': [...governanceExercises, ...architectureExercises, ...implementationExercises].filter(e => e.type === 'matching').length
    }
  }
}
