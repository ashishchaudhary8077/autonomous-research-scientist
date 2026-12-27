/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: {
          950: '#050505',
          900: '#0a0a0a',
          800: '#171717',
        },
        accent: {
          primary: '#3b82f6',
          secondary: '#8b5cf6',
        }
      }
    },
  },
  plugins: [],
}
