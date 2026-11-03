// «Что, если Claude станет президентом?» — 20 с: два AI-блока Seedance (Magnific) + счётчик, шкала и подписи в стиле «Heatwave Park».
import React from "react";
import {
  AbsoluteFill,
  Audio,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont as loadSerif } from "@remotion/google-fonts/PTSerif";
import { loadFont as loadSans } from "@remotion/google-fonts/InterTight";

const serif = loadSerif("italic", { weights: ["400"], subsets: ["cyrillic", "latin"] }).fontFamily;
loadSerif("normal", { weights: ["400"], subsets: ["cyrillic", "latin"] });
const sans = loadSans("normal", { weights: ["500", "600"], subsets: ["cyrillic", "latin"] }).fontFamily;

export const WHATIF_FPS = 30;
export const WHATIF_FRAMES = 20 * WHATIF_FPS;
const BLOCK = 10 * WHATIF_FPS;
const ACCENT = "#6fd6cf"; // бирюзовое слово, как в превью
const TERRA = "#d9774b"; // цвет Claude

// Безопасная зона Reels (checklist): слева 60, справа 120, сверху 220, снизу 420.
const SAFE = { left: 60, right: 120, top: 220, bottom: 420 };

// Подписи: [начало, конец] в секундах; *слово* = акцент. Перетайминг по голосу — после озвучки.
const CAPTIONS: [number, number, string][] = [
  [0.2, 3.0, "Что, если Claude станет *президентом*?"],
  [3.0, 4.3, "День *первый*."],
  [4.3, 7.2, "Он ответил на *каждое* письмо граждан."],
  [7.2, 10.0, "Все 140 миллионов. *До обеда.*"],
  [10.0, 11.4, "День *сотый*."],
  [11.4, 15.2, "Пробок нет. Очередей нет. Бюджет сходится *до копейки*."],
  [15.2, 20.0, "Но каждый указ начинается словами: *«Отличный вопрос!»*"],
];

const fmt = (n: number) => Math.round(n).toLocaleString("ru-RU").replace(/,/g, " ");

const Caption: React.FC<{ text: string; dur: number }> = ({ text, dur }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inP = spring({ frame, fps, config: { damping: 200 }, durationInFrames: 8 });
  const out = interpolate(frame, [dur * fps - 5, dur * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const parts = text.split("*");
  return (
    <div
      style={{
        position: "absolute",
        left: SAFE.left + 40,
        right: SAFE.right + 20,
        top: 1190,
        textAlign: "center",
        fontFamily: serif,
        fontStyle: "italic",
        fontSize: 58,
        lineHeight: 1.22,
        color: "white",
        textShadow: "0 2px 14px rgba(0,0,0,.55), 0 1px 3px rgba(0,0,0,.6)",
        opacity: inP * out,
        transform: `translateY(${(1 - inP) * 14}px)`,
      }}
    >
      {parts.map((p, i) => (
        <span key={i} style={i % 2 ? { color: ACCENT } : undefined}>
          {p}
        </span>
      ))}
    </div>
  );
};

const Hud: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / WHATIF_FPS;
  const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
  const day = Math.round(interpolate(t, [10.0, 10.8], [1, 100], clamp));
  const letters = interpolate(t, [4.3, 7.4], [0, 140_000_000], clamp);
  const approval = interpolate(t, [0, 10, 15, 18.5], [51, 74, 97, 99], clamp);
  const jams = t < 10 ? "есть" : "0";
  const queue = t < 10 ? "3 ч 40 мин" : "0";
  const fadeIn = interpolate(frame, [6, 18], [0, 1], clamp);
  const pulse = t >= 10 && t < 10.8 ? 1.06 : 1;
  const label: React.CSSProperties = { fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 3.2, color: "rgba(255,255,255,.82)" };
  const row: React.CSSProperties = { fontFamily: sans, fontWeight: 500, fontSize: 20, letterSpacing: 1.6, color: "rgba(255,255,255,.9)", marginTop: 6 };
  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <div style={{ position: "absolute", left: SAFE.left, top: 760, textShadow: "0 1px 6px rgba(0,0,0,.65), 0 0 2px rgba(0,0,0,.5)" }}>
        <div style={label}>ДЕНЬ ПРЕЗИДЕНТСТВА</div>
        <div style={{ fontFamily: serif.replace(" Italic", ""), fontStyle: "normal", fontSize: 120, lineHeight: 1, color: "white", marginTop: 6, transform: `scale(${pulse})`, transformOrigin: "left center" }}>
          {day}
        </div>
        <div style={{ ...row, marginTop: 14 }}>ПИСЕМ ОТВЕЧЕНО · {fmt(letters)}</div>
        <div style={row}>ПРОБКИ · {jams}</div>
        <div style={row}>ОЧЕРЕДЬ В МФЦ · {queue}</div>
      </div>
      {/* Шкала одобрения справа, внутри безопасной зоны */}
      <div style={{ position: "absolute", right: SAFE.right + 6, top: 560, height: 560, width: 12, borderRadius: 6, background: "rgba(40,30,30,.28)", boxShadow: "0 0 0 1px rgba(255,255,255,.35)" }}>
        <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: `${approval}%`, borderRadius: 5, background: `linear-gradient(to top, ${TERRA}, #f2c38f)` }} />
      </div>
      <div style={{ position: "absolute", right: SAFE.right - 30, top: 1136, width: 120, textAlign: "center", ...label, fontSize: 16, letterSpacing: 2 }}>
        ОДОБРЕНИЕ
        <div style={{ fontSize: 26, color: "white", letterSpacing: 0, marginTop: 4 }}>{Math.round(approval)}%</div>
      </div>
    </AbsoluteFill>
  );
};

export const WhatIfClaude: React.FC<{ voice?: string; clipVolume?: number }> = ({ voice, clipVolume = 0.35 }) => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {["whatif/block01.mp4", "whatif/block02.mp4"].map((src, i) => (
        <Sequence key={src} from={i * BLOCK} durationInFrames={BLOCK}>
          <OffthreadVideo src={staticFile(src)} volume={clipVolume} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Sequence>
      ))}
      <Hud />
      {CAPTIONS.map(([a, b, text]) => (
        <Sequence key={text} from={Math.round(a * WHATIF_FPS)} durationInFrames={Math.round((b - a) * WHATIF_FPS)}>
          <Caption text={text} dur={b - a} />
        </Sequence>
      ))}
      {voice ? <Audio src={staticFile(voice)} /> : null}
    </AbsoluteFill>
  );
};
