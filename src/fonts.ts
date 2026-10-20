import { loadFont as loadComfortaa } from "@remotion/google-fonts/Comfortaa";
import { loadFont as loadCaveat } from "@remotion/google-fonts/Caveat";
import { loadFont as loadGolosText } from "@remotion/google-fonts/GolosText";
import { loadFont as loadInterTight } from "@remotion/google-fonts/InterTight";
import { loadFont as loadManrope } from "@remotion/google-fonts/Manrope";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
import { loadFont as loadOswald } from "@remotion/google-fonts/Oswald";
import { loadFont as loadPlayfairDisplay } from "@remotion/google-fonts/PlayfairDisplay";
import { loadFont as loadRaleway } from "@remotion/google-fonts/Raleway";
import { loadFont as loadRubik } from "@remotion/google-fonts/Rubik";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";
import { CaptionFont, loadFont } from "./load-font";

// Шрифты-кандидаты для субтитров (все с кириллицей, бесплатные). Ключ = имя в списке выбора.
export const FONT_KEYS = [
  "Evolventa",
  "Montserrat",
  "Unbounded",
  "Onest",
  "GolosText",
  "Manrope",
  "Rubik",
  "InterTight",
  "Oswald",
  "Caveat",
  "PlayfairDisplay",
  "Comfortaa",
  "Raleway",
] as const;

export type FontKey = (typeof FONT_KEYS)[number];

type Loaded = { fontFamily: string; waitUntilDone: () => Promise<void> };

const SUBSETS = ["cyrillic", "latin"] as const;

// Загрузка вызывается только для выбранного шрифта, чтобы не тянуть все сразу.
const LOADERS: Record<Exclude<FontKey, "Evolventa">, () => Loaded> = {
  Montserrat: () => loadMontserrat("normal", { weights: ["800"], subsets: [...SUBSETS] }),
  Unbounded: () => loadUnbounded("normal", { weights: ["700"], subsets: [...SUBSETS] }),
  Onest: () => loadOnest("normal", { weights: ["700"], subsets: [...SUBSETS] }),
  GolosText: () => loadGolosText("normal", { weights: ["700"], subsets: [...SUBSETS] }),
  Manrope: () => loadManrope("normal", { weights: ["800"], subsets: [...SUBSETS] }),
  Rubik: () => loadRubik("normal", { weights: ["700"], subsets: [...SUBSETS] }),
  InterTight: () => loadInterTight("normal", { weights: ["800"], subsets: [...SUBSETS] }),
  Oswald: () => loadOswald("normal", { weights: ["600"], subsets: [...SUBSETS] }),
  Caveat: () => loadCaveat("normal", { weights: ["700"], subsets: [...SUBSETS] }),
  PlayfairDisplay: () =>
    loadPlayfairDisplay("normal", { weights: ["800"], subsets: [...SUBSETS] }),
  Comfortaa: () => loadComfortaa("normal", { weights: ["700"], subsets: [...SUBSETS] }),
  Raleway: () => loadRaleway("normal", { weights: ["800"], subsets: [...SUBSETS] }),
};

// Толщина, под которую загружен каждый шрифт
export const FONT_WEIGHT: Record<FontKey, number> = {
  Evolventa: 700,
  Montserrat: 800,
  Unbounded: 700,
  Onest: 700,
  GolosText: 700,
  Manrope: 800,
  Rubik: 700,
  InterTight: 800,
  Oswald: 600,
  Caveat: 700,
  PlayfairDisplay: 800,
  Comfortaa: 700,
  Raleway: 800,
};

export const loadSubtitleFont = async (key: FontKey): Promise<string> => {
  if (key === "Evolventa") {
    await loadFont();
    return CaptionFont;
  }

  const loaded = LOADERS[key]();
  await loaded.waitUntilDone();
  return loaded.fontFamily;
};
