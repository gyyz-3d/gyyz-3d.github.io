"use client";

import { Moon, Sun } from "@phosphor-icons/react/dist/ssr";

export function ThemeToggle({ zh }: { zh: boolean }) {
  return (
    <button
      className="theme-toggle"
      type="button"
      onClick={() => {
        const root = document.documentElement;
        const theme = getComputedStyle(root).colorScheme === "dark"
          ? "light"
          : "dark";
        root.dataset.campusTheme = theme;
        try {
          localStorage.setItem("campus-theme", theme);
        } catch {
          // Private browsing may allow only a temporary choice.
        }
      }}
    >
      <span className="day-only">
        <Moon size={21} aria-hidden />
        <span className="sr-only">{zh ? "切换深色模式" : "Use dark mode"}</span>
      </span>
      <span className="night-only">
        <Sun size={21} aria-hidden />
        <span className="sr-only">
          {zh ? "切换浅色模式" : "Use light mode"}
        </span>
      </span>
    </button>
  );
}
