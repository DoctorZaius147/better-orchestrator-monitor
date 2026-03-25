import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#0066cc',
          dark: '#004d99',
        },
      },
    },
  },
  plugins: [],
  // Safelist dynamic status colours so Tailwind doesn't purge them
  safelist: [
    'bg-green-800', 'bg-yellow-400', 'bg-red-700', 'bg-blue-700',
    'bg-amber-400', 'bg-green-200', 'bg-yellow-200', 'bg-red-200',
    'bg-gray-400', 'text-white', 'text-black', 'text-gray-500',
  ],
}

export default config
