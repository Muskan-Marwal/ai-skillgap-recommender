/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        // Palette A — Cool Blue / Teal
        brand: {
          50:  '#e8f8fd',
          100: '#c5eef9',
          200: '#8dddf4',
          300: '#4dc9ec',
          400: '#2FB6D9',  // primary accent
          500: '#1a9dbf',
          600: '#1281a0',
          700: '#0e6481',
          800: '#0d4f66',
          900: '#0c3d50',
          950: '#061f2a',
        },
        // Semantic status colors (preserved)
        ready: {
          light: '#dcfce7',
          DEFAULT: '#16a34a',
          dark: '#14532d',
          border: '#86efac',
        },
        developing: {
          light: '#fef3c7',
          DEFAULT: '#d97706',
          dark: '#78350f',
          border: '#fde047',
        },
        gap: {
          light: '#ffe4e6',
          DEFAULT: '#e11d48',
          dark: '#881337',
          border: '#fda4af',
        },
        // Palette A surface / nav tokens
        nav: '#0E2A3D',
        surface: {
          dark:  '#0A1D2B',
          card:  '#132D3F',
          panel: '#0E2A3D',
        },
        navtext: '#EAF7FB',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
