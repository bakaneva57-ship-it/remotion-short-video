import React from "react";
import { continueRender, delayRender, staticFile } from "remotion";

// Шрифт из папки «монтаж/fonts»: DrukCyr Heavy для заголовков и акцентов.
// Мелкие подписи (вес 500) остаются на Onest, жирные (700/800) идут заглавными.
export const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = React.useState(() => delayRender("display-font"));
  React.useEffect(() => {
    const f = new FontFace("Display", `url(${staticFile("yt/fonts/DrukCyr-Heavy.ttf")})`);
    f.load()
      .then(() => {
        document.fonts.add(f);
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
  return (
    <>
      <style>{`
        [style*="font-weight: 700"], [style*="font-weight: 800"] { text-transform: uppercase; letter-spacing: 0.01em; }
        [style*="font-weight: 500"] { font-family: Onest, sans-serif !important; text-transform: none !important; }
      `}</style>
      {children}
    </>
  );
};

export const INK = "#141210";
export const PAPER = "#FFFDF6";
export const CREAM = "#F6EEDF";
export const RED = "#E5352B";
export const PINK = "#EC7AB2";
export const GREEN = "#12975B";
