import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: "#0A0A0F",
        surface: "#13131A",
        "surface-raised": "#1B1B24",
        border: "#26262F",
        foreground: "#F2F2F5",
        muted: "#8B8B99",
        accent: {
          from: "#3B82F6",
          to: "#A855F7",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      backgroundImage: {
        "accent-gradient": "linear-gradient(90deg, #3B82F6 0%, #A855F7 100%)",
      },
      boxShadow: {
        glow: "0 0 40px -10px rgba(139, 92, 246, 0.35)",
      },
    },
  },
  plugins: [],
};

export default config;
