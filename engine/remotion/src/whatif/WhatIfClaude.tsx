// «Что, если Claude станет президентом?» — 50 с: пять AI-блоков Seedance (Magnific) + счётчик, шкала и подписи в стиле «Heatwave Park».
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
export const WHATIF_FRAMES = 50 * WHATIF_FPS;
const BLOCK = 10 * WHATIF_FPS;
const ACCENT = "#6fd6cf"; // бирюзовое слово, как в превью
const TERRA = "#d9774b"; // цвет Claude

// Безопасная зона Reels (checklist): слева 60, справа 120, сверху 220, снизу 420.
const SAFE = { left: 60, right: 120, top: 220, bottom: 420 };

// Подписи: [начало, конец] в секундах; *слово* = акцент. Тайминг по словам голоса (GigaAM, 3.11).
const CAPTIONS: [number, number, string][] = [
  [0.2, 2.79, "Что, если Claude станет *президентом*?"],
  [2.79, 4.03, "День *первый*."],
  [4.03, 6.43, "Он ответил на *каждое* письмо граждан."],
  [6.43, 10.0, "Все 140 миллионов. *До обеда.*"],
  [10.1, 11.51, "День *сотый*."],
  [11.51, 15.58, "Пробок нет. Очередей нет. Бюджет сходится *до копейки*."],
  [15.58, 20.0, "Но каждый указ начинается словами: *«Отличный вопрос!»*"],
  [20.1, 21.49, "День *трёхсотый*."],
  [21.49, 25.29, "Claude сам пишет законы, сам их проверяет и сам себя *хвалит*."],
  [25.29, 30.0, "Страна работает *как часы*."],
  [30.15, 34.2, "А в пятницу в 14:00 страна *встала*."],
  [40.1, 42.84, "*19:00.* Президент вернулся."],
  [42.84, 45.16, "Но пока его не было, народ решил: *выборы*."],
  [45.16, 47.32, "А напротив уже поднимают *второй флаг*…"],
  [47.32, 50.0, "Кто победит? *Продолжение следует.*"],
];
// Голос Fish («Игривая Женщина», S2-Pro, скорость 1.2): [файл, начало в секундах].
const VOICE: [string, number][] = [
  ["vo01", 0], ["vo02", 10], ["vo03", 20], ["vo04a", 30], ["vo04b", 34.0], ["vo05", 39.85],
];
const LIMIT: [number, number] = [34.2, 39.8];
const ELECT = 44.65; // слово «выборы»: счётчик «до выборов», очередь на выборы // карточка «лимит исчерпан» и обратный отсчёт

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
  const day = Math.round(interpolate(t, [10.0, 10.8, 20.0, 20.8], [1, 100, 100, 300], clamp));
  const inLimit = t >= LIMIT[0] && t < 40;
  const left = Math.round(18000 * (1 - interpolate(t, [LIMIT[0] + 0.3, LIMIT[1]], [0, 1], clamp)));
  const hms = `${Math.floor(left / 3600)}:${String(Math.floor((left % 3600) / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")}`;
  const [title, value] = inLimit ? ["ПРЕЗИДЕНТ ВЕРНЁТСЯ ЧЕРЕЗ", hms] : t >= ELECT ? ["ДО ВЫБОРОВ", "7 дней"] : ["ДЕНЬ ПРЕЗИДЕНТСТВА", String(day)];
  const laws = interpolate(t, [21.5, 25.6], [0, 12_000], clamp);
  const letters = interpolate(t, [4.3, 7.4], [0, 140_000_000], clamp);
  const approval = interpolate(t, [0, 10, 15, 18.5, 34.2, 36.2, 40, 42], [51, 74, 97, 99, 99, 3, 3, 64], clamp);
  const jams = t < 10 ? "есть" : t >= 31.5 && t < 40 ? "10 баллов" : "0";
  const queue = t < 10 ? ["ОЧЕРЕДЬ В МФЦ", "3 ч 40 мин"] : t >= ELECT ? ["ОЧЕРЕДЬ НА ВЫБОРЫ", "2 км"] : ["ОЧЕРЕДЬ В МФЦ", "0"];
  const fadeIn = interpolate(frame, [6, 18], [0, 1], clamp);
  const pulse = (t >= 10 && t < 10.8) || (t >= 20 && t < 20.8) || (t >= ELECT && t < ELECT + 0.6) ? 1.06 : 1;
  const label: React.CSSProperties = { fontFamily: sans, fontWeight: 600, fontSize: 19, letterSpacing: 3.2, color: "rgba(255,255,255,.82)" };
  const row: React.CSSProperties = { fontFamily: sans, fontWeight: 500, fontSize: 20, letterSpacing: 1.6, color: "rgba(255,255,255,.9)", marginTop: 6 };
  return (
    <AbsoluteFill style={{ opacity: fadeIn }}>
      <div style={{ position: "absolute", left: SAFE.left, top: 760, textShadow: "0 1px 6px rgba(0,0,0,.65), 0 0 2px rgba(0,0,0,.5)" }}>
        <div style={label}>{title}</div>
        <div style={{ fontFamily: serif.replace(" Italic", ""), fontStyle: "normal", fontSize: 120, lineHeight: 1, color: "white", marginTop: 6, transform: `scale(${pulse})`, transformOrigin: "left center" }}>
          {value}
        </div>
        <div style={{ ...row, marginTop: 14 }}>ПИСЕМ ОТВЕЧЕНО · {fmt(letters)}</div>
        <div style={row}>ЗАКОНОВ ПРИНЯТО · {fmt(laws)}</div>
        <div style={row}>ПРОБКИ · {jams}</div>
        <div style={row}>{queue[0]} · {queue[1]}</div>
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

// Карточка в духе интерфейса чата: «лимит исчерпан». Без чужих логотипов.
const LimitCard: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const inP = spring({ frame, fps, config: { damping: 14, stiffness: 160 } });
  const out = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const shake = frame < 12 ? Math.sin(frame * 2.4) * (12 - frame) * 0.9 : 0;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(20,22,30,.38)", opacity: Math.min(inP, 1) * out }} />
      <div
        style={{
          position: "absolute", left: 110, right: 150, top: 420, padding: "44px 46px 40px",
          background: "#f7f3ec", borderRadius: 30, boxShadow: "0 24px 60px rgba(0,0,0,.35)",
          opacity: out, transform: `translateX(${shake}px) scale(${0.85 + 0.15 * inP})`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
          <div style={{ width: 52, height: 52, borderRadius: 26, background: TERRA, color: "white", fontFamily: sans, fontWeight: 600, fontSize: 34, display: "flex", alignItems: "center", justifyContent: "center" }}>!</div>
          <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 44, color: "#2b2620", lineHeight: 1.1 }}>Лимит сообщений исчерпан</div>
        </div>
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 34, color: "#6b6258", marginTop: 22, lineHeight: 1.3 }}>
          Президент вернётся в 19:00
        </div>
        <div style={{ marginTop: 30, display: "inline-block", padding: "14px 28px", borderRadius: 16, background: "#e9e2d6", fontFamily: sans, fontWeight: 600, fontSize: 28, color: "#9a9086" }}>
          Улучшить тариф страны
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const WhatIfClaude: React.FC<{ withVoice?: boolean; clipVolume?: number }> = ({ withVoice = true, clipVolume = 0.22 }) => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {[1, 2, 3, 4, 5].map((n) => `whatif/block0${n}.mp4`).map((src, i) => (
        <Sequence key={src} from={i * BLOCK} durationInFrames={BLOCK}>
          <OffthreadVideo src={staticFile(src)} volume={clipVolume} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Sequence>
      ))}
      <Hud />
      <Sequence from={Math.round(LIMIT[0] * WHATIF_FPS)} durationInFrames={Math.round((LIMIT[1] - LIMIT[0]) * WHATIF_FPS)}>
        <LimitCard />
      </Sequence>
      {CAPTIONS.map(([a, b, text]) => (
        <Sequence key={text} from={Math.round(a * WHATIF_FPS)} durationInFrames={Math.round((b - a) * WHATIF_FPS)}>
          <Caption text={text} dur={b - a} />
        </Sequence>
      ))}
      {withVoice
        ? VOICE.map(([name, at]) => (
            <Sequence key={name} from={Math.round(at * WHATIF_FPS)}>
              <Audio src={staticFile(`whatif/vo/${name}.mp3`)} />
            </Sequence>
          ))
        : null}
    </AbsoluteFill>
  );
};
