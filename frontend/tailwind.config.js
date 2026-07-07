// tailwind.config.js
module.exports = {
  content: ['./src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        background: '#F8F8F7',
        surface: '#FFFFFF',
        primary: '#1B4332',
        accent: '#C8A96A',
        text: '#111111',
        secondary: '#6B7280',
        border: '#E7E5E4',
        success: '#22C55E',
        warning: '#F59E0B',
        danger: '#EF4444',
      },
      spacing: {
        2: '8px',
        4: '16px',
        6: '24px',
        8: '32px',
      },
      borderRadius: {
        lg: '20px', // task cards
        xl: '24px', // modals
        '2xl': '32px', // large containers
        md: '12px', // panels
        sm: '8px',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        glass: '0 4px 30px rgba(0, 0, 0, 0.1)',
        card: '0 2px 8px rgba(0,0,0,0.07)',
      },
    },
  },
  plugins: [],
};
