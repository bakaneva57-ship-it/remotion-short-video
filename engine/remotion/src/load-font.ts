import { continueRender, delayRender, staticFile } from "remotion";

// Единственный шрифт проекта: Evolventa Bold (файл пользователя, public/fonts).
export const CaptionFont = "Evolventa";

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

  continueRender(waitForFont);
};
