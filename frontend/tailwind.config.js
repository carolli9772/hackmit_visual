export default {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: {
    extend: {
      colors: {
        sage: '#B8D8BA',      // Light sage green
        cream: '#D9DBBC',     // Warm cream
        peach: '#FCDDBC',     // Soft peach
        rose: '#EF959D',      // Muted rose
        plum: '#69585F',      // Deep plum
        // Enhanced grays for better contrast
        'gray-750': '#374151',
        'gray-850': '#1F2937',
      }
    }
  },
  plugins: []
};
