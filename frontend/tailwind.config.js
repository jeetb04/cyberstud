/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      colors: {
        neon: {
          green: '#00ff41',
          cyan: '#00d4ff',
          darkgreen: '#00cc33',
        },
        cyber: {
          bg: '#0a0a0a',
          card: '#111111',
          border: '#1a1a2e',
          surface: '#161625',
        },
      },
      boxShadow: {
        neon: '0 0 10px rgba(0, 255, 65, 0.3), 0 0 20px rgba(0, 255, 65, 0.1)',
        'neon-cyan': '0 0 10px rgba(0, 212, 255, 0.3), 0 0 20px rgba(0, 212, 255, 0.1)',
      },
      fontFamily: {
        mono: ['"Fira Code"', '"Cascadia Code"', '"JetBrains Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
};
