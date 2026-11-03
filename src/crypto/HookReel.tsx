import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Onest";
import subsData from "./hook-subs.json";

// Ролик из исходника заказчика: говорящая голова как есть, ключевые слова появляются на графитовых плашках
// (белый жирный шрифт), внизу белые подписи. Без неона, без мокапов. Правила: docs/projects/crypto-test/rules.md.
const { fontFamily } = loadFont("normal", { weights: ["800"], subsets: ["cyrillic", "latin"] });
const subs = subsData as { text: string; start: number; end: number }[];

export const HOOK_FPS = 30;
export const HOOK_FRAMES = 1222; // длина hook-cut.mp4 (40,7 с)

const GRAPHITE = "#2A2B2E";

// Ключевые надписи: время (с) в готовом ролике, привязано к словам речи.
const KEYS: { from: number; to: number; text: string }[] = [
  { from: 0.9, to: 3.4, text: "Быстро ошибся" },
  { from: 3.6, to: 5.2, text: "Долго расхлёбывал" },
  { from: 5.3, to: 7.0, text: "Всё шло хорошо" },
  { from: 7.1, to: 10.4, text: "Первые большие деньги" },
  { from: 11.0, to: 14.9, text: "Квадроциклы и мотоциклы" },
  { from: 17.4, to: 20.5, text: "Идея: заработать больше" },
  { from: 27.0, to: 28.9, text: "Больше денег" },
  { from: 29.0, to: 31.2, text: "Выше доходность" },
  { from: 31.3, to: 33.1, text: "Больше зарабатываешь" },
  { from: 34.3, to: 35.6, text: "Чистая прибыль" },
  { from: 36.0, to: 38.5, text: "Казалось: всё просто" },
  { from: 38.8, to: 40.7, text: "Что было дальше?" },
];

const KeyPlate: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  if (t < from || t > to + 0.2) return null;
  const pop = spring({ frame: Math.round((t - from) * fps), fps, config: { damping: 12, stiffness: 180 }, durationInFrames: 16 });
  const out = interpolate(t, [to, to + 0.2], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const size = Math.max(44, Math.min(72, Math.floor(640 / (text.length * 0.56))));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 880, display: "flex", justifyContent: "center", opacity: out, transform: `translateY(${(1 - pop) * 40}px) scale(${0.88 + 0.12 * pop})` }}>
      <div style={{ padding: "12px 28px 14px", background: GRAPHITE, borderRadius: 18, border: "2px solid rgba(255,255,255,.14)", boxShadow: "0 12px 30px rgba(0,0,0,.4)", fontFamily, fontWeight: 800, fontSize: size, lineHeight: 1.05, color: "#fff", letterSpacing: -1.5, whiteSpace: "nowrap" }}>
        {text}
      </div>
    </div>
  );
};

const Subtitles: React.FC<{ t: number }> = ({ t }) => {
  const cur = subs.find((x) => t >= x.start && t < x.end + 0.12);
  if (!cur) return null;
  const size = Math.max(40, Math.min(58, Math.floor(640 / (cur.text.length * 0.6))));
  return (
    <div style={{ position: "absolute", left: 30, right: 30, top: 1130, height: 80, display: "flex", justifyContent: "center", alignItems: "center", fontFamily, fontWeight: 800, fontSize: size, color: "#fff", letterSpacing: -1, textShadow: "0 3px 14px rgba(0,0,0,.75)", whiteSpace: "nowrap" }}>
      {cur.text}
    </div>
  );
};

export const HookReel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ background: GRAPHITE }}>
      <OffthreadVideo src={staticFile("crypto/hook-cut.mp4")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <AbsoluteFill style={{ background: "linear-gradient(to bottom, rgba(0,0,0,0) 62%, rgba(0,0,0,.4) 100%)" }} />
      {KEYS.map((k) => (
        <KeyPlate key={k.from} {...k} />
      ))}
      <Subtitles t={t} />
    </AbsoluteFill>
  );
};
