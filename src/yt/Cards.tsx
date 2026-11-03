import React from "react";
import { AbsoluteFill, continueRender, delayRender, Img, staticFile } from "remotion";

// Карточки на весь экран (стиль мудборда v2): только шрифты из библиотеки «монтаж/fonts».
const INK = "#141210";
const CREAM = "#F6EEDF";
const RED = "#E5352B";
const GRID =
  "linear-gradient(rgba(20,18,16,.07) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(20,18,16,.07) 1.5px, transparent 1.5px)";

export type CardProps = {
  bg: "cream" | "dark";
  kicker?: string;
  big: string;
  bigSize?: number;
  strike?: string;
  sub?: string;
  img?: string;
  imgW?: number;
  hole?: { w: number; h: number };
  accent?: string;
};

const Gate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = React.useState(() => delayRender("fonts"));
  React.useEffect(() => {
    const fs = [
      new FontFace("Display", `url(${staticFile("yt/fonts/DrukCyr-Heavy.ttf")})`),
      new FontFace("Body", `url(${staticFile("yt/fonts/Evolventa-Bold.otf")})`),
    ];
    Promise.all(fs.map((f) => f.load()))
      .then((l) => {
        l.forEach((f) => document.fonts.add(f));
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
  return <>{children}</>;
};

export const Card: React.FC<CardProps> = ({ bg, kicker, big, bigSize = 170, strike, sub, img, imgW = 760, hole, accent = RED }) => {
  const dark = bg === "dark";
  const fg = dark ? "#fff" : INK;
  return (
    <Gate>
      <AbsoluteFill
        style={
          dark
            ? {
                backgroundImage: "radial-gradient(rgba(255,255,255,.13) 1.6px, transparent 1.7px), radial-gradient(ellipse at 50% 40%, #1b1b22 0%, #0c0c10 80%)",
                backgroundSize: "44px 44px, 100% 100%",
              }
            : { background: CREAM, backgroundImage: GRID, backgroundSize: "230px 250px" }
        }
      />
      <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 26, textAlign: "center" }}>
        {kicker ? <div style={{ fontFamily: "Display", fontSize: 96, color: accent, textTransform: "uppercase", lineHeight: 1 }}>{kicker}</div> : null}
        {img ? (
          <div style={{ width: imgW, border: `6px solid ${dark ? "rgba(255,255,255,.25)" : INK}`, borderRadius: 14, overflow: "hidden", lineHeight: 0, boxShadow: "0 40px 90px rgba(0,0,0,.35)" }}>
            <Img src={staticFile(img)} style={{ width: "100%", display: "block" }} />
          </div>
        ) : null}
        {hole ? <div style={{ width: hole.w, height: hole.h }} /> : null}
        {strike ? (
          <div style={{ fontFamily: "Display", fontSize: 120, color: dark ? "#ffffffcc" : INK, textTransform: "uppercase", textDecoration: "line-through", textDecorationColor: RED, textDecorationThickness: 10, lineHeight: 1 }}>{strike}</div>
        ) : null}
        <div style={{ fontFamily: "Display", fontSize: bigSize, color: fg, textTransform: "uppercase", lineHeight: 0.98, padding: "0 90px" }} dangerouslySetInnerHTML={{ __html: big }} />
        {sub ? <div style={{ fontFamily: "Body", fontSize: 50, color: dark ? "#d6d2c8" : INK, padding: "0 140px", lineHeight: 1.2 }}>{sub}</div> : null}
      </AbsoluteFill>
    </Gate>
  );
};
