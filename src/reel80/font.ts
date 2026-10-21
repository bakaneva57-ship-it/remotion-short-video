import { loadFont } from "@remotion/google-fonts/Onest";

// Шрифт для стиля "$80 Edit" (пока Onest: гротеск с кириллицей, лёгкое и жирное начертания).
const loaded = loadFont("normal", {
  weights: ["400", "500", "700"],
  subsets: ["cyrillic", "latin"],
});

export const REEL_FONT = loaded.fontFamily;
export const waitReelFont = (): Promise<void> => loaded.waitUntilDone();
