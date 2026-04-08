import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: "#172126",
        parchment: "#f6f0e7",
        ochre: "#c46d2d",
        slateblue: "#406184",
        pine: "#29473a",
      },
      fontFamily: {
        display: ["Iowan Old Style", "Palatino Linotype", "Book Antiqua", "serif"],
        body: ["Avenir Next", "Segoe UI", "sans-serif"],
      },
      boxShadow: {
        card: "0 24px 80px rgba(23, 33, 38, 0.12)",
      },
    },
  },
  plugins: [],
};

export default config;

