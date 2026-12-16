// Progress tracking composable for quizzes, exercises, and chapter completion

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
  book: 'a' | 'b' | 'c'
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

const STORAGE_KEY = 'governed-by-design-progress'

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

  const getQuizResultsByBook = (book: 'a' | 'b' | 'c'): QuizResult[] => {
    const prefix = book
    return progress.value.quizResults.filter(r => r.questionId.startsWith(prefix))
  }

  const getQuizScore = (book: 'a' | 'b' | 'c'): { correct: number; total: number } => {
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

  const getExerciseProgressByBook = (book: 'a' | 'b' | 'c'): ExerciseProgress[] => {
    const prefix = book
    return progress.value.exerciseProgress.filter(e => e.exerciseId.startsWith(prefix))
  }

  // Chapter progress
  const markChapterComplete = (book: 'a' | 'b' | 'c', chapter: number) => {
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

  const isChapterComplete = (book: 'a' | 'b' | 'c', chapter: number): boolean => {
    return progress.value.chapterProgress.some(
      c => c.book === book && c.chapter === chapter && c.completed
    )
  }

  const getCompletedChapters = (book: 'a' | 'b' | 'c'): number[] => {
    return progress.value.chapterProgress
      .filter(c => c.book === book && c.completed)
      .map(c => c.chapter)
      .sort((a, b) => a - b)
  }

  // Overall statistics
  const getOverallStats = () => {
    const quizzes = {
      a: getQuizScore('a'),
      b: getQuizScore('b'),
      c: getQuizScore('c')
    }

    const exercises = {
      a: getExerciseProgressByBook('a').filter(e => e.completed).length,
      b: getExerciseProgressByBook('b').filter(e => e.completed).length,
      c: getExerciseProgressByBook('c').filter(e => e.completed).length
    }

    const chapters = {
      a: getCompletedChapters('a').length,
      b: getCompletedChapters('b').length,
      c: getCompletedChapters('c').length
    }

    return {
      quizzes,
      exercises,
      chapters,
      totalQuizzesAnswered: quizzes.a.total + quizzes.b.total + quizzes.c.total,
      totalQuizzesCorrect: quizzes.a.correct + quizzes.b.correct + quizzes.c.correct,
      totalExercisesCompleted: exercises.a + exercises.b + exercises.c,
      totalChaptersCompleted: chapters.a + chapters.b + chapters.c
    }
  }

  // Reset progress
  const resetProgress = () => {
    progress.value = { ...defaultProgress, lastUpdated: Date.now() }
    saveProgress()
  }

  const resetBookProgress = (book: 'a' | 'b' | 'c') => {
    progress.value.quizResults = progress.value.quizResults.filter(
      r => !r.questionId.startsWith(book)
    )
    progress.value.exerciseProgress = progress.value.exerciseProgress.filter(
      e => !e.exerciseId.startsWith(book)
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
