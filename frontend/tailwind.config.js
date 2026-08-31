/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class', // enable class-based dark mode
  content: ['./src/**/*.{js,jsx,ts,tsx,html}'],
  theme: {
    extend: {
      colors: {
        riskLow: '#10B981',      // green-500
        riskMedium: '#F59E0B',   // amber-500
        riskHigh: '#EF4444',    // red-500
        actionAllow: '#10B981',
        actionReview: '#F59E0B',
        actionHold: '#EF4444',
      },
    },
  },
  plugins: [],
};
