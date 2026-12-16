// Progress tracking composable for quizzes, exercises, and chapter completion
import { BOOK_PREFIX, type BookId } from '~/utils/links'

interface QuizResult {
  questionId: string
  correct: boolean
  timestamp: number
}

interface ExerciseProgress {
  exerciseId: string
  completed: boolean
  completedItems?: number
  totalItems?: number
  timestamp: number
}

interface ChapterProgress {
  book: BookId
  chapter: number
  completed: boolean
  timestamp: number
}

interface UserProgress {
  quizResults: QuizResult[]
  exerciseProgress: ExerciseProgress[]
  chapterProgress: ChapterProgress[]
  lastUpdated: number
}

// v2: book ids are governance, architecture and implementation; quiz ids use the chapter prefix.
const STORAGE_KEY = 'governed-by-design-progress-v2'

// Quiz and exercise ids start with the lower-case chapter prefix, e.g. gov-4-q1, gov-ex1.
const idPrefix = (book: BookId) => `${BOOK_PREFIX[book].toLowerCase()}-`

const defaultProgress: UserProgress = {
  quizResults: [],
  exerciseProgress: [],
  chapterProgress: [],
  lastUpdated: Date.now()
}

export function useProgress() {
  const progress = useState<UserProgress>('user-progress', () => defaultProgress)

  // Load from localStorage on client side
  const loadProgress = () => {
    if (typeof window !== 'undefined') {
      try {
        const stored = localStorage.getItem(STORAGE_KEY)
        if (stored) {
          progress.value = JSON.parse(stored)
        }
      } catch (e) {
        console.error('Failed to load progress:', e)
      }
    }
  }

  // Save to localStorage
  const saveProgress = () => {
    if (typeof window !== 'undefined') {
      try {
        progress.value.lastUpdated = Date.now()
        localStorage.setItem(STORAGE_KEY, JSON.stringify(progress.value))
      } catch (e) {
        console.error('Failed to save progress:', e)
      }
    }
  }

  // Quiz progress
  const recordQuizAnswer = (questionId: string, correct: boolean) => {
    // Remove any existing result for this question
    progress.value.quizResults = progress.value.quizResults.filter(
      r => r.questionId !== questionId
    )
    // Add new result
    progress.value.quizResults.push({
      questionId,
      correct,
      timestamp: Date.now()
    })
    saveProgress()
  }

  const getQuizResult = (questionId: string): QuizResult | undefined => {
    return progress.value.quizResults.find(r => r.questionId === questionId)
  }

  const getQuizResultsByBook = (book: BookId): QuizResult[] => {
    const prefix = idPrefix(book)
    return progress.value.quizResults.filter(r => r.questionId.startsWith(prefix))
  }

  const getQuizScore = (book: BookId): { correct: number; total: number } => {
    const results = getQuizResultsByBook(book)
    return {
      correct: results.filter(r => r.correct).length,
      total: results.length
    }
  }

  // Exercise progress
  const recordExerciseProgress = (
    exerciseId: string,
    completed: boolean,
    completedItems?: number,
    totalItems?: number
  ) => {
    // Remove any existing progress for this exercise
    progress.value.exerciseProgress = progress.value.exerciseProgress.filter(
      e => e.exerciseId !== exerciseId
    )
    // Add new progress
    progress.value.exerciseProgress.push({
      exerciseId,
      completed,
      completedItems,
      totalItems,
      timestamp: Date.now()
    })
    saveProgress()
  }

  const getExerciseProgress = (exerciseId: string): ExerciseProgress | undefined => {
    return progress.value.exerciseProgress.find(e => e.exerciseId === exerciseId)
  }

  const getExerciseProgressByBook = (book: BookId): ExerciseProgress[] => {
    const prefix = idPrefix(book)
    return progress.value.exerciseProgress.filter(e => e.exerciseId.startsWith(prefix))
  }

  // Chapter progress
  const markChapterComplete = (book: BookId, chapter: number) => {
    // Remove any existing progress for this chapter
    progress.value.chapterProgress = progress.value.chapterProgress.filter(
      c => !(c.book === book && c.chapter === chapter)
    )
    // Add new progress
    progress.value.chapterProgress.push({
      book,
      chapter,
      completed: true,
      timestamp: Date.now()
    })
    saveProgress()
  }

  const isChapterComplete = (book: BookId, chapter: number): boolean => {
    return progress.value.chapterProgress.some(
      c => c.book === book && c.chapter === chapter && c.completed
    )
  }

  const getCompletedChapters = (book: BookId): number[] => {
    return progress.value.chapterProgress
      .filter(c => c.book === book && c.completed)
      .map(c => c.chapter)
      .sort((a, b) => a - b)
  }

  // Overall statistics
  const getOverallStats = () => {
    const quizzes = {
      governance: getQuizScore('governance'),
      architecture: getQuizScore('architecture'),
      implementation: getQuizScore('implementation')
    }

    const exercises = {
      governance: getExerciseProgressByBook('governance').filter(e => e.completed).length,
      architecture: getExerciseProgressByBook('architecture').filter(e => e.completed).length,
      implementation: getExerciseProgressByBook('implementation').filter(e => e.completed).length
    }

    const chapters = {
      governance: getCompletedChapters('governance').length,
      architecture: getCompletedChapters('architecture').length,
      implementation: getCompletedChapters('implementation').length
    }

    return {
      quizzes,
      exercises,
      chapters,
      totalQuizzesAnswered: quizzes.governance.total + quizzes.architecture.total + quizzes.implementation.total,
      totalQuizzesCorrect: quizzes.governance.correct + quizzes.architecture.correct + quizzes.implementation.correct,
      totalExercisesCompleted: exercises.governance + exercises.architecture + exercises.implementation,
      totalChaptersCompleted: chapters.governance + chapters.architecture + chapters.implementation
    }
  }

  // Reset progress
  const resetProgress = () => {
    progress.value = { ...defaultProgress, lastUpdated: Date.now() }
    saveProgress()
  }

  const resetBookProgress = (book: BookId) => {
    progress.value.quizResults = progress.value.quizResults.filter(
      r => !r.questionId.startsWith(idPrefix(book))
    )
    progress.value.exerciseProgress = progress.value.exerciseProgress.filter(
      e => !e.exerciseId.startsWith(idPrefix(book))
    )
    progress.value.chapterProgress = progress.value.chapterProgress.filter(
      c => c.book !== book
    )
    saveProgress()
  }

  // Initialize on client side
  onMounted(() => {
    loadProgress()
  })

  return {
    progress: readonly(progress),
    loadProgress,
    // Quiz
    recordQuizAnswer,
    getQuizResult,
    getQuizResultsByBook,
    getQuizScore,
    // Exercise
    recordExerciseProgress,
    getExerciseProgress,
    getExerciseProgressByBook,
    // Chapter
    markChapterComplete,
    isChapterComplete,
    getCompletedChapters,
    // Stats
    getOverallStats,
    // Reset
    resetProgress,
    resetBookProgress
  }
}
