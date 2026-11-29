/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#050A18",
          900: "#0A1229",
          800: "#111C3D",
          700: "#1B2A52",
        },
      },
      boxShadow: {
        glowBlue: "0 0 30px -8px rgba(59, 130, 246, 0.35)",
        glowRed: "0 0 30px -8px rgba(239, 68, 68, 0.35)",
        glowTeal: "0 0 30px -8px rgba(16, 185, 129, 0.35)",
      },
    },
  },
  plugins: [],
};
