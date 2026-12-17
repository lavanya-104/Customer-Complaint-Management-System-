/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: '#F8F6F8',
          subtle: '#F2EEF3',
          card: '#FFFFFF',
        },
        lavender: {
          light: '#EFEBF2',
          DEFAULT: '#D9D0DE',
          dark: '#C8BED0',
        },
        mauve: {
          light: '#CEABB9',
          DEFAULT: '#BC8DA0',
          dark: '#A67389',
        },
        berry: {
          50: '#FDF2F5',
          100: '#FCE7ED',
          200: '#F9D0DC',
          500: '#AB4967', // Accent berry
          600: '#A04668', // Primary berry
          700: '#8A3756',
          800: '#6C2B44',
          900: '#522034',
          DEFAULT: '#A04668',
          accent: '#AB4967',
        },
        forest: {
          950: '#060B09',
          DEFAULT: '#0C1713', // Dark forest green
          surface: '#14231E',
          border: '#1F332B',
          muted: '#2A433A',
        },
        // Semantic status tags
        status: {
          open: {
            bg: '#FEE2E2',
            text: '#991B1B',
            border: '#FCA5A5'
          },
          in_progress: {
            bg: '#FEF3C7',
            text: '#92400E',
            border: '#FCD34D'
          },
          escalated: {
            bg: '#FFE4E6',
            text: '#9F1239',
            border: '#FDA4AF'
          },
          resolved: {
            bg: '#DCFCE7',
            text: '#166534',
            border: '#86EFAC'
          },
          closed: {
            bg: '#F3F4F6',
            text: '#374151',
            border: '#D1D5DB'
          }
        },
        sentiment: {
          positive: {
            bg: '#ECFDF5',
            text: '#065F46',
            badge: '#10B981'
          },
          neutral: {
            bg: '#F3F4F6',
            text: '#4B5563',
            badge: '#6B7280'
          },
          negative: {
            bg: '#FFF1F2',
            text: '#BE123C',
            badge: '#F43F5E'
          }
        }
      },
      fontFamily: {
        sans: ['"Plus Jakarta Sans"', 'Inter', 'system-ui', '-apple-system', 'sans-serif'],
        display: ['Outfit', '"Plus Jakarta Sans"', 'sans-serif'],
      },
      boxShadow: {
        'subtle': '0 1px 3px 0 rgba(12, 23, 19, 0.04), 0 1px 2px -1px rgba(12, 23, 19, 0.04)',
        'card': '0 4px 20px -2px rgba(12, 23, 19, 0.05), 0 2px 6px -1px rgba(12, 23, 19, 0.03)',
        'card-hover': '0 10px 25px -4px rgba(12, 23, 19, 0.08), 0 4px 10px -2px rgba(12, 23, 19, 0.04)',
        'dropdown': '0 12px 30px -4px rgba(12, 23, 19, 0.12), 0 6px 12px -2px rgba(12, 23, 19, 0.06)',
        'berry-glow': '0 4px 14px 0 rgba(160, 70, 104, 0.35)',
      },
      borderRadius: {
        'xl': '0.875rem',
        '2xl': '1.125rem',
        '3xl': '1.5rem',
      }
    },
  },
  plugins: [],
}
