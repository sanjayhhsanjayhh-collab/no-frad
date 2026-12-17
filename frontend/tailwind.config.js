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
          900: '#0a1128',
          800: '#101f42',
          700: '#1c2e5a',
          600: '#283d70',
        },
        brand: {
          blue: '#1a56db',
          cyan: '#0284c7',
          verified: '#15803d', // green
          warning: '#d97706',  // amber
          danger: '#dc2626',   // red
        }
      }
    },
  },
  plugins: [],
}
