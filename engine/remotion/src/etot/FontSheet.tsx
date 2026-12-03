import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { loadFont as montserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as comfortaa } from "@remotion/google-fonts/Comfortaa";
import { loadFont as montAlt } from "@remotion/google-fonts/MontserratAlternates";
import { loadFont as pacifico } from "@remotion/google-fonts/Pacifico";

// Лист шрифтов подписей (20.11, её правка «шрифт более девчачий»): один кадр героини, одна и та же фраза четырьмя шрифтами. Выбирает она.
const ROWS = [
  { n: "0", name: "Montserrat (сейчас)", font: () => montserrat("normal", { weights: ["700"], subsets: ["latin", "cyrillic"] }).fontFamily, weight: 700 },
  { n: "1", name: "Comfortaa — круглый, мягкий", font: () => comfortaa("normal", { weights: ["700"], subsets: ["latin", "cyrillic"] }).fontFamily, weight: 700 },
  { n: "2", name: "Montserrat Alternates — тот же гротеск, но с закруглёнными буквами", font: () => montAlt("normal", { weights: ["700"], subsets: ["latin", "cyrillic"] }).fontFamily, weight: 700 },
  { n: "3", name: "Pacifico — рукописный, нежный", font: () => pacifico("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] }).fontFamily, weight: 400 },
];

export const FontSheet: React.FC<{ bg: string }> = ({ bg }) => {
  const fams = React.useState(() => ROWS.map((r) => r.font()))[0];
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <Img src={staticFile(bg)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,0.25), rgba(0,0,0,0.55) 40%, rgba(0,0,0,0.7))" }} />
      {ROWS.map((r, i) => (
        <div key={r.n} style={{ position: "absolute", left: 40, right: 40, top: 300 + i * 360, textAlign: "center", color: "#fff", textShadow: "0 2px 8px rgba(0,0,0,0.55)" }}>
          <div style={{ fontFamily: "Helvetica Neue, Arial, sans-serif", fontSize: 34, opacity: 0.85, marginBottom: 18 }}>{r.n} · {r.name}</div>
          <div style={{ fontFamily: fams[i], fontWeight: r.weight, fontSize: 86, lineHeight: 1.1 }}>я путешествовала</div>
          <div style={{ fontFamily: fams[i], fontWeight: r.weight, fontSize: 86, lineHeight: 1.1, marginTop: 10 }}>с парнем</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};
