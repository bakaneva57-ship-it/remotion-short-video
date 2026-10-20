import { loadFont as loadInter } from "@remotion/google-fonts/Inter";
import { loadFont as loadTinos } from "@remotion/google-fonts/Tinos";
import { continueRender, delayRender, staticFile } from "remotion";

export const CaptionFont = "Evolventa";

const tinos = loadTinos("normal", {
  weights: ["700"],
  subsets: ["cyrillic", "latin"],
});
const inter = loadInter("normal", {
  weights: ["800"],
  subsets: ["cyrillic", "latin"],
});

// Шрифты тем: засечки (тема "Стикер") и гротеск (тема "Стекло").
export const SerifFont = tinos.fontFamily;
export const GroteskFont = inter.fontFamily;

let loaded = false;

export const loadFont = async (): Promise<void> => {
  if (loaded) {
    return Promise.resolve();
  }

  const waitForFont = delayRender();

  loaded = true;

  const font = new FontFace(
    CaptionFont,
    `url('${staticFile("fonts/Evolventa-Bold.otf")}') format('opentype')`,
    { weight: "700" },
  );

  await font.load();
  document.fonts.add(font);
  await Promise.all([tinos.waitUntilDone(), inter.waitUntilDone()]);

  continueRender(waitForFont);
};
