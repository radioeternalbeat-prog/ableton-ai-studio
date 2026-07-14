import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Ableton-inspired dark theme
        ableton: {
          bg: "#1e1e1e",
          surface: "#2a2a2a",
          elevated: "#3a3a3a",
          border: "#4a4a4a",
          text: "#e8e8e8",
          muted: "#999999",
          accent: "#ff764d",    // Ableton orange
          accent2: "#00d4aa",   // Teal for MIDI
          accent3: "#7c5cff",   // Purple for AI
          success: "#4caf50",
          warning: "#ff9800",
          danger: "#f44336",
          meter: "#a8d844",     // Green meter
        },
      },
      fontFamily: {
        mono: ["JetBrains Mono", "Fira Code", "monospace"],
        sans: ["Inter", "system-ui", "sans-serif"],
      },
      animation: {
        "pulse-slow": "pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite",
        "meter": "meter 0.1s ease-out",
      },
    },
  },
  plugins: [],
};

export default config;
