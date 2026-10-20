export const FRAME = { width: 1080, height: 1920 } as const;

export type LayoutName = "split" | "overlay" | "intro" | "mix";

// Верхняя половина: графика. Нижняя: видео с человеком.
export const TOP_HEIGHT = 960;

// Субтитры: центр плашки на границе графики и видео (split) или ниже середины (overlay).
export const SUBTITLE_HEIGHT = 150;
export const SUBTITLE_CENTER_SPLIT = TOP_HEIGHT;
export const SUBTITLE_CENTER_OVERLAY = 1130;

// Цвета берутся из CSS-переменных выбранной темы (см. tokens/theme.tsx),
// поэтому все блоки автоматически меняют вид вместе с темой.
export const COLORS = {
  background: "var(--bg)",
  card: "var(--card)",
  cardBorder: "var(--card-border)",
  text: "var(--text)",
  muted: "var(--muted)",
  accent: "var(--accent)",
  accentSoft: "var(--accent-soft)",
  onAccent: "var(--on-accent)",
  surface: "var(--surface)",
  danger: "var(--danger)",
} as const;
