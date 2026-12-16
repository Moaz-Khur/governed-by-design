import type { Config } from 'tailwindcss'
import typography from '@tailwindcss/typography'

// Esploro Group Press palette: ink (navy) and gold on paper.
export default {
  content: [
    './components/**/*.{js,vue,ts}',
    './layouts/**/*.vue',
    './pages/**/*.vue',
    './plugins/**/*.{js,ts}',
    './utils/**/*.ts',
    './app.vue',
  ],
  // No dark theme yet; 'class' keeps the dark: variants in older components inert.
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        ink: {
          50: '#f2f5f8',
          100: '#e1e8ef',
          200: '#c3d0dd',
          300: '#9bb0c4',
          400: '#5f7d99',
          500: '#3a5876',
          600: '#24445f',
          DEFAULT: '#14324f',
          700: '#14324f',
          800: '#102a43',
          900: '#0d2338',
        },
        gold: {
          50: '#faf7ee',
          100: '#f2ecd8',
          200: '#e4d6ac',
          300: '#d2bc7e',
          400: '#c6ab66',
          DEFAULT: '#b79b52',
          500: '#b79b52',
          600: '#9c8340',
          700: '#7c6833',
          800: '#5e4f27',
          900: '#43381c',
        },
        paper: '#fbfaf7',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        serif: ['"EB Garamond"', 'Garamond', 'Georgia', 'serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace'],
      },
      typography: () => ({
        DEFAULT: {
          css: {
            maxWidth: '72ch',
            color: '#273544',
            'h1, h2, h3, h4': {
              fontFamily: '"EB Garamond", Garamond, Georgia, serif',
              color: '#0d2338',
              fontWeight: '600',
            },
            'h1 a, h2 a, h3 a, h4 a': {
              color: 'inherit',
              textDecoration: 'none',
            },
            a: {
              color: '#14324f',
              textDecorationColor: '#b79b52',
              '&:hover': { color: '#9c8340' },
            },
            'code::before': { content: '""' },
            'code::after': { content: '""' },
          },
        },
      }),
    },
  },
  plugins: [typography],
} satisfies Config
