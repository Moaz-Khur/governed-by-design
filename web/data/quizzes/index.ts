// Central export for all quiz and exercise data

export type { QuizQuestion, Exercise } from './book-a'

import { bookAQuizzes, bookAExercises } from './book-a'
import { bookBQuizzes, bookBExercises } from './book-b'
import { bookCQuizzes, bookCExercises } from './book-c'

export const allQuizzes = {
  a: bookAQuizzes,
  b: bookBQuizzes,
  c: bookCQuizzes
}

export const allExercises = {
  a: bookAExercises,
  b: bookBExercises,
  c: bookCExercises
}

export function getQuizzesByBook(book: 'a' | 'b' | 'c') {
  return allQuizzes[book]
}

export function getExercisesByBook(book: 'a' | 'b' | 'c') {
  return allExercises[book]
}

export function getQuizzesByChapter(book: 'a' | 'b' | 'c', chapter: number) {
  return allQuizzes[book].filter(q => q.chapter === chapter)
}

export function getExercisesByChapter(book: 'a' | 'b' | 'c', chapter: number) {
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
    total: bookAQuizzes.length + bookBQuizzes.length + bookCQuizzes.length,
    byBook: {
      a: bookAQuizzes.length,
      b: bookBQuizzes.length,
      c: bookCQuizzes.length
    },
    byDifficulty: {
      beginner: [...bookAQuizzes, ...bookBQuizzes, ...bookCQuizzes].filter(q => q.difficulty === 'beginner').length,
      intermediate: [...bookAQuizzes, ...bookBQuizzes, ...bookCQuizzes].filter(q => q.difficulty === 'intermediate').length,
      advanced: [...bookAQuizzes, ...bookBQuizzes, ...bookCQuizzes].filter(q => q.difficulty === 'advanced').length
    },
    byType: {
      'multiple-choice': [...bookAQuizzes, ...bookBQuizzes, ...bookCQuizzes].filter(q => q.type === 'multiple-choice').length,
      'true-false': [...bookAQuizzes, ...bookBQuizzes, ...bookCQuizzes].filter(q => q.type === 'true-false').length,
      'scenario': [...bookAQuizzes, ...bookBQuizzes, ...bookCQuizzes].filter(q => q.type === 'scenario').length
    }
  }
}

export function getExerciseStats() {
  return {
    total: bookAExercises.length + bookBExercises.length + bookCExercises.length,
    byBook: {
      a: bookAExercises.length,
      b: bookBExercises.length,
      c: bookCExercises.length
    },
    byType: {
      'checklist': [...bookAExercises, ...bookBExercises, ...bookCExercises].filter(e => e.type === 'checklist').length,
      'case-study': [...bookAExercises, ...bookBExercises, ...bookCExercises].filter(e => e.type === 'case-study').length,
      'reflection': [...bookAExercises, ...bookBExercises, ...bookCExercises].filter(e => e.type === 'reflection').length,
      'matching': [...bookAExercises, ...bookBExercises, ...bookCExercises].filter(e => e.type === 'matching').length
    }
  }
}
