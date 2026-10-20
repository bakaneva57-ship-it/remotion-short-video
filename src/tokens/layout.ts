export const FRAME = { width: 1080, height: 1920 } as const;

// Верхняя половина: графика. Нижняя: видео с человеком.
export const TOP_HEIGHT = 960;

// Субтитры стоят на границе графики и видео (центр плашки на y = TOP_HEIGHT).
export const SUBTITLE_HEIGHT = 150;
export const SUBTITLE_BOTTOM = FRAME.height - TOP_HEIGHT - SUBTITLE_HEIGHT / 2;

export const COLORS = {
  background: "#0b0d12",
  card: "rgba(255, 255, 255, 0.06)",
  cardBorder: "rgba(255, 255, 255, 0.14)",
  text: "#ffffff",
  muted: "rgba(255, 255, 255, 0.6)",
  accent: "#39E508",
  danger: "#FF4D4D",
} as const;
