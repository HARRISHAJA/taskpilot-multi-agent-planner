/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        navy: {
          50: '#F0F4F8',
          100: '#D9E2EC',
          500: '#1F3A5F',
          600: '#172C48',
          700: '#112238',
          800: '#0B1726',
          900: '#060D17',
        },
        teal: {
          50: '#F0FDF9',
          100: '#CCFBF1',
          500: '#2E7D6B',
          600: '#246556',
          700: '#1B4D42',
        },
        slate: {
          500: '#3E6B8A',
          600: '#30546D',
          700: '#233E51',
        },
        amber: {
          500: '#C9891A',
          600: '#A46E13',
        }
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Cascadia Code', 'Consolas', 'monospace'],
      },
      animation: {
        'pulse-subtle': 'pulse 2.5s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'fade-in': 'fadeIn 0.3s ease-in-out',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0', transform: 'translateY(4px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        }
      }
    },
  },
  plugins: [],
}
