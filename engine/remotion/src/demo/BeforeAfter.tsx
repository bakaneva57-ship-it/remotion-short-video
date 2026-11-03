import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  Freeze,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

// Демо «до / после»: сверху наш монтаж (вырезаны запинки, субтитры, моушн), снизу исходник.
// Формат как у референса @alice.merash: заголовок, два окна, синий градиент.

const FPS = 30;
export const BEFORE_AFTER_FRAMES = 415;
const CUT_FRAMES = 349; // длина файла без запинок (11,64 с)
const ORIG_FRAMES = 414; // исходник 13,82 с

const { fontFamily: SERIF } = loadPlayfair("normal", { weights: ["700"], subsets: ["latin"] });
const { fontFamily: SANS } = loadOnest("normal", { weights: ["500", "700", "900"], subsets: ["cyrillic", "latin"] });

// Что оставили из исходника: [начало, конец] в секундах, смещение в смонтированном ролике.
const KEPT = [
  { a: 0.32, b: 6.15, off: 0 },
  { a: 6.58, b: 9.89, off: 5.83 },
  { a: 11.3, b: 13.8, off: 9.14 },
];
const ORIG_DUR = 13.82;
const toEdit = (src: number): number => {
  for (const k of KEPT) {
    if (src >= k.a - 0.001 && src <= k.b + 0.001) return k.off + (src - k.a);
  }
  return -1;
};
const toFrame = (src: number): number => Math.round(toEdit(src) * FPS);

// Слова (исходное время, сек). Слово «Имеем» (запинка) вырезано и сюда не попадает.
type W = { t: string; s: number; e: number; key?: boolean };
const WORDS: W[] = [
  { t: "А", s: 0.39, e: 0.67 },
  { t: "вот", s: 0.67, e: 0.83 },
  { t: "такую", s: 0.83, e: 1.07 },
  { t: "штуку", s: 1.07, e: 1.39 },
  { t: "он", s: 1.39, e: 1.59 },
  { t: "мне", s: 1.59, e: 1.67 },
  { t: "сделал.", s: 1.67, e: 2.03, key: true },
  { t: "Я", s: 2.03, e: 2.11 },
  { t: "не", s: 2.11, e: 2.23 },
  { t: "знаю,", s: 2.23, e: 2.51 },
  { t: "насколько", s: 2.51, e: 2.83 },
  { t: "она", s: 2.83, e: 3.03 },
  { t: "сработает,", s: 3.03, e: 3.55, key: true },
  { t: "потому", s: 3.55, e: 3.79 },
  { t: "что", s: 3.79, e: 3.87 },
  { t: "она", s: 3.87, e: 4.07 },
  { t: "всё", s: 4.07, e: 4.27 },
  { t: "ещё", s: 4.27, e: 4.43 },
  { t: "довольно", s: 4.43, e: 4.75 },
  { t: "шаблонная,", s: 4.75, e: 5.87, key: true },
  { t: "но", s: 5.87, e: 6.12 },
  { t: "слава", s: 6.63, e: 6.91, key: true },
  { t: "богу,", s: 6.91, e: 7.23, key: true },
  { t: "мы", s: 7.23, e: 7.35 },
  { t: "с", s: 7.35, e: 7.43 },
  { t: "вами,", s: 7.43, e: 7.75 },
  { t: "у", s: 7.75, e: 7.91 },
  { t: "мамы", s: 7.91, e: 8.35 },
  { t: "умные", s: 8.35, e: 8.79, key: true },
  { t: "гении.", s: 8.79, e: 9.89, key: true },
  { t: "умеем", s: 11.34, e: 11.74 },
  { t: "думать", s: 11.74, e: 11.98 },
  { t: "самостоятельно", s: 11.98, e: 12.94, key: true },
  { t: "всё", s: 12.94, e: 13.18 },
  { t: "ещё.", s: 13.18, e: 13.71 },
];
// Границы экранов субтитров (индексы первого слова каждого экрана).
const CHUNK_STARTS = [0, 4, 7, 10, 13, 16, 19, 20, 23, 26, 28, 30, 32, 33];

type Chunk = { words: (W & { f: number })[]; from: number; to: number };
const CHUNKS: Chunk[] = CHUNK_STARTS.map((st, i) => {
  const en = CHUNK_STARTS[i + 1] ?? WORDS.length;
  const ws = WORDS.slice(st, en).map((w) => ({ ...w, f: toFrame(w.s) }));
  return { words: ws, from: ws[0].f, to: 0 };
}).map((c, i, arr) => ({ ...c, to: i + 1 < arr.length ? arr[i + 1].from : CUT_FRAMES }));

// Плашки: стеклянные карточки с тонкой иконкой (без эмодзи и стикеров).
type IconName = "sparkles" | "help" | "layers" | "heart" | "bulb" | "arrow";
type Sticker = { src: number; dur: number; icon: IconName; tag: string; text: string; strike?: boolean };
const STICKERS: Sticker[] = [
  { src: 1.67, dur: 1.5, icon: "sparkles", tag: "нейросеть", text: "сделал ИИ" },
  { src: 2.5, dur: 1.9, icon: "help", tag: "вопрос", text: "сработает?" },
  { src: 4.75, dur: 1.5, icon: "layers", tag: "минус", text: "шаблонно", strike: true },
  { src: 6.63, dur: 1.5, icon: "heart", tag: "выдох", text: "слава богу" },
  { src: 8.35, dur: 1.8, icon: "bulb", tag: "идея", text: "умные гении" },
  { src: 11.74, dur: 1.9, icon: "arrow", tag: "вывод", text: "сами!" },
];

// Звуки: [исходное время или кадр, файл, громкость]
const SFX: { f: number; file: string; vol: number }[] = [
  { f: 0, file: "whoosh.mp3", vol: 0.4 },
  { f: toFrame(1.67), file: "glass-pop.mp3", vol: 0.3 },
  { f: toFrame(2.5), file: "glass-pop.mp3", vol: 0.3 },
  { f: toFrame(4.75), file: "glass-pop.mp3", vol: 0.3 },
  { f: toFrame(6.63), file: "sweep.mp3", vol: 0.25 },
  { f: toFrame(8.35), file: "glass-pop.mp3", vol: 0.3 },
  { f: toFrame(11.74), file: "sweep.mp3", vol: 0.25 },
  { f: Math.round(5.83 * FPS), file: "swish.wav", vol: 0.3 },
  { f: Math.round(9.14 * FPS), file: "swish.wav", vol: 0.3 },
  { f: CUT_FRAMES + 2, file: "glass-pop.mp3", vol: 0.35 },
];


// Геометрия кадра 1080 x 1920
const BOX_X = 40;
const BOX_W = 1000;
const BOX_H = 562;
const TOP_Y = 330;
const BOT_Y = 1040;

const GoldText: React.FC<{ children: React.ReactNode; size: number; shine?: number }> = ({ children, size, shine = 0 }) => (
  <div
    style={{
      fontFamily: SERIF,
      fontWeight: 700,
      fontSize: size,
      letterSpacing: 4,
      backgroundImage: `linear-gradient(100deg,#b8821f 0%,#ffe9a0 ${20 + shine * 60}%,#d9a52e ${35 + shine * 60}%,#b8821f 100%)`,
      WebkitBackgroundClip: "text",
      backgroundClip: "text",
      color: "transparent",
      filter: "drop-shadow(0 6px 14px rgba(0,10,60,.45))",
      lineHeight: 1,
    }}
  >
    {children}
  </div>
);

const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg,#07125f 0%,#1646d0 38%,#38b6ff 78%,#9cf3ff 100%)" }}>
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            width: 760,
            height: 760,
            borderRadius: "50%",
            left: 540 + Math.cos(t * 0.7 + i * 2.1) * 360 - 380,
            top: 700 + Math.sin(t * 0.55 + i * 1.7) * 620 - 380 + i * 160,
            background: `radial-gradient(circle,${["rgba(120,200,255,.45)", "rgba(80,120,255,.45)", "rgba(190,240,255,.35)"][i]},transparent 65%)`,
            filter: "blur(30px)",
          }}
        />
      ))}
      {Array.from({ length: 26 }).map((_, i) => {
        const x = (i * 211) % 1080;
        const speed = 40 + ((i * 37) % 70);
        const y = 1960 - ((t * speed + i * 140) % 2040);
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x,
              top: y,
              width: 6 + (i % 4) * 3,
              height: 6 + (i % 4) * 3,
              borderRadius: "50%",
              background: "rgba(255,255,255,.55)",
              opacity: 0.3 + (i % 3) * 0.2,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

const Title: React.FC = () => {
  const frame = useCurrentFrame();
  const letters = "CLAUDE".split("");
  const shine = interpolate(frame % 120, [0, 120], [-0.3, 1.3]);
  return (
    <div style={{ position: "absolute", top: 120, left: 0, width: 1080, display: "flex", justifyContent: "center", gap: 6 }}>
      {letters.map((l, i) => {
        const p = spring({ frame: frame - i * 3, fps: FPS, config: { damping: 10, stiffness: 160 } });
        return (
          <div
            key={i}
            style={{
              opacity: interpolate(p, [0, 0.4], [0, 1], { extrapolateRight: "clamp" }),
              transform: `translateY(${(1 - p) * -120}px) scale(${1 + (1 - p) * 1.4}) rotate(${(1 - p) * (i % 2 ? 25 : -25)}deg)`,
              filter: `blur(${(1 - p) * 10}px)`,
            }}
          >
            <GoldText size={170} shine={shine}>
              {l}
            </GoldText>
          </div>
        );
      })}
    </div>
  );
};

const Label: React.FC<{ y: number; text: string; delay: number }> = ({ y, text, delay }) => {
  const frame = useCurrentFrame();
  const p = spring({ frame: frame - delay, fps: FPS, config: { damping: 12 } });
  return (
    <div
      style={{
        position: "absolute",
        top: y,
        width: 1080,
        display: "flex",
        justifyContent: "center",
        opacity: p,
        transform: `scale(${0.6 + p * 0.4})`,
      }}
    >
      <GoldText size={84}>{text}</GoldText>
    </div>
  );
};

// Окно с видео: выпрыгивает, мягкая рамка со свечением.
const Frame: React.FC<{ y: number; delay: number; glow?: boolean; children: React.ReactNode }> = ({ y, delay, glow, children }) => {
  const frame = useCurrentFrame();
  const p = spring({ frame: frame - delay, fps: FPS, config: { damping: 14, stiffness: 120 } });
  const pulse = 0.5 + 0.5 * Math.sin(frame / 9);
  return (
    <div
      style={{
        position: "absolute",
        left: BOX_X,
        top: y,
        width: BOX_W,
        height: BOX_H,
        borderRadius: 46,
        overflow: "hidden",
        opacity: interpolate(p, [0, 0.5], [0, 1], { extrapolateRight: "clamp" }),
        transform: `translateY(${(1 - p) * 220}px) scale(${0.8 + p * 0.2})`,
        border: "4px solid rgba(255,255,255,.65)",
        boxShadow: glow
          ? `0 0 ${40 + pulse * 40}px rgba(255,225,120,${0.35 + pulse * 0.3}), 0 24px 60px rgba(0,10,80,.55)`
          : "0 24px 60px rgba(0,10,80,.5)",
      }}
    >
      {children}
    </div>
  );
};

// Подъезд камеры и «удары» зума на ключевых словах и на склейках.
const useZoom = (): { scale: number; flash: number } => {
  const frame = useCurrentFrame();
  let scale = interpolate(frame, [0, CUT_FRAMES], [1.0, 1.07], { extrapolateRight: "clamp" });
  let flash = 0;
  WORDS.filter((w) => w.key).forEach((w) => {
    const f = toFrame(w.s);
    if (f < 0) return;
    const d = frame - f;
    if (d >= 0 && d < 16) scale += 0.03 * (1 - d / 16);
  });
  [Math.round(5.83 * FPS), Math.round(9.14 * FPS)].forEach((f) => {
    const d = frame - f;
    if (d >= 0 && d < 8) {
      scale += 0.06 * (1 - d / 8);
      flash = Math.max(flash, 0.3 * (1 - d / 8));
    }
  });
  return { scale, flash };
};

// Субтитры в стиле проекта («$80 Edit»): Onest, кремовый цвет, мягкое свечение,
// слова появляются по одному в момент произнесения (подъём + проявление из размытия), текст не прыгает.
const CREAM = "#f6ead7";
const CREAM_BRIGHT = "#fffaf0";

const CapWord: React.FC<{ w: W & { f: number }; big: boolean; last: boolean }> = ({ w, big, last }) => {
  const frame = useCurrentFrame();
  const local = frame - w.f;
  const appear = spring({ frame: local, fps: FPS, config: { damping: 15, stiffness: 190 } });
  const active = frame >= w.f && frame < toFrame(w.e) + 1;
  return (
    <span
      style={{
        display: "inline-block",
        marginRight: last ? 0 : "0.26em",
        opacity: local < 0 ? 0 : Math.min(1, appear * 1.25),
        transform: `translateY(${(1 - appear) * 28}px) scale(${0.94 + 0.06 * appear})`,
        filter: `blur(${(1 - appear) * 9}px)`,
        color: active || w.key ? CREAM_BRIGHT : CREAM,
        textShadow: `0 0 ${active ? 24 : 16}px rgba(255,214,160,${active ? 0.6 : w.key ? 0.45 : 0.2}), 0 2px 14px rgba(0,0,0,.6)`,
      }}
    >
      {w.t.replace(/[.,]/g, "").toLowerCase()}
    </span>
  );
};

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const chunk = CHUNKS.find((c) => frame >= c.from && frame < c.to);
  if (!chunk) return null;
  const exit = interpolate(frame, [chunk.to - 6, chunk.to], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const ws = chunk.words;
  const half = ws.length >= 3 ? Math.floor(ws.length / 2) : 0;
  const small = ws.slice(0, half);
  const big = ws.slice(half);
  const bigSize = big.some((w) => w.t.length > 11) ? 62 : ws.length >= 3 ? 76 : 88;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 34,
        textAlign: "center",
        fontFamily: SANS,
        lineHeight: 1.08,
        opacity: exit,
      }}
    >
      {small.length > 0 ? (
        <div style={{ fontSize: 42, fontWeight: 500, letterSpacing: "-0.01em" }}>
          {small.map((w, i) => (
            <CapWord key={i} w={w} big={false} last={i === small.length - 1} />
          ))}
        </div>
      ) : null}
      <div style={{ fontSize: bigSize, fontWeight: 700, letterSpacing: "-0.025em", marginTop: 4 }}>
        {big.map((w, i) => (
          <CapWord key={i} w={w} big last={i === big.length - 1} />
        ))}
      </div>
    </div>
  );
};

const ICONS: Record<IconName, React.ReactNode> = {
  sparkles: <path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z" />,
  help: (
    <>
      <circle cx="12" cy="12" r="9" />
      <path d="M9.6 9.6a2.5 2.5 0 1 1 3.4 2.3c-.7.4-1 .9-1 1.6" />
      <circle cx="12" cy="17" r=".7" fill="currentColor" />
    </>
  ),
  layers: (
    <>
      <rect x="4" y="4" width="16" height="6" rx="2" />
      <rect x="4" y="14" width="16" height="6" rx="2" />
    </>
  ),
  heart: <path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" />,
  bulb: <path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2.1h5c0-.9.4-1.6 1-2.1A6 6 0 0 0 12 3z" />,
  arrow: <path d="M7 17L17 7M9 7h8v8" />,
};

// Стеклянная карточка: плавное проявление (подъём, проявление из размытия, раскрытие текста слева направо),
// рамка выделения «как в Figma» с угловыми точками, мягкий уход. Без вылета и подпрыгивания.
const StickerView: React.FC<{ s: Sticker }> = ({ s }) => {
  const frame = useCurrentFrame();
  const total = Math.round(s.dur * FPS);
  const ease = Easing.bezier(0.16, 1, 0.3, 1);
  const inP = ease(interpolate(frame, [0, 18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const outP = interpolate(frame, [total - 12, total], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.in(Easing.cubic),
  });
  const reveal = ease(interpolate(frame, [4, 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const handles = interpolate(frame, [16, 26, total - 14, total - 6], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const strike = ease(interpolate(frame, [18, 32], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const float = Math.sin(frame / 14) * 3;
  const opacity = inP * (1 - outP);
  const H = 12;
  return (
    <div
      style={{
        position: "absolute",
        right: 34,
        top: 30,
        opacity,
        transform: `translateY(${(1 - inP) * 26 - outP * 10 + float}px) scale(${0.97 + inP * 0.03})`,
        filter: `blur(${(1 - inP) * 8 + outP * 4}px)`,
      }}
    >
      <div
        style={{
          position: "relative",
          display: "flex",
          alignItems: "center",
          gap: 16,
          padding: "16px 28px 16px 16px",
          borderRadius: 28,
          background: "linear-gradient(135deg,rgba(255,255,255,.34),rgba(255,255,255,.14))",
          backdropFilter: "blur(22px) saturate(1.4)",
          WebkitBackdropFilter: "blur(22px) saturate(1.4)",
          border: "1.5px solid rgba(255,255,255,.6)",
          boxShadow: "0 18px 40px rgba(0,15,80,.35), inset 0 1px 0 rgba(255,255,255,.7)",
        }}
      >
        <div
          style={{
            width: 64,
            height: 64,
            borderRadius: 20,
            background: "linear-gradient(145deg,#ffffff,#cfe6ff)",
            color: "#1646d0",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: "0 6px 16px rgba(0,20,100,.25)",
          }}
        >
          <svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            {ICONS[s.icon]}
          </svg>
        </div>
        <div style={{ clipPath: `inset(0 ${(1 - reveal) * 100}% 0 0)`, position: "relative" }}>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 21, letterSpacing: "0.14em", textTransform: "uppercase", color: "rgba(255,255,255,.82)", textShadow: "0 1px 8px rgba(0,15,80,.5)" }}>
            {s.tag}
          </div>
          <div style={{ position: "relative", fontFamily: SANS, fontWeight: 700, fontSize: 44, lineHeight: 1.1, color: "#ffffff", letterSpacing: "-0.02em", textShadow: "0 2px 14px rgba(0,15,80,.55)", whiteSpace: "nowrap" }}>
            {s.text}
            {s.strike ? (
              <div style={{ position: "absolute", left: 0, top: "56%", height: 4, width: `${strike * 100}%`, borderRadius: 2, background: "#ff7a86" }} />
            ) : null}
          </div>
        </div>
        {[
          [-H / 2, -H / 2],
          [null, -H / 2],
          [-H / 2, null],
          [null, null],
        ].map(([l, t], i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              width: H,
              height: H,
              borderRadius: 3,
              background: "#fff",
              border: "2px solid #4da3ff",
              opacity: handles,
              ...(l !== null ? { left: l } : { right: -H / 2 }),
              ...(t !== null ? { top: t } : { bottom: -H / 2 }),
            }}
          />
        ))}
      </div>
    </div>
  );
};

const Badge: React.FC = () => {
  const frame = useCurrentFrame();
  const f = frame - CUT_FRAMES;
  const p = spring({ frame: f, fps: FPS, config: { damping: 8, stiffness: 170 } });
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: 190,
        display: "flex",
        justifyContent: "center",
        transform: `scale(${p}) rotate(${Math.sin(f / 2.5) * 2}deg)`,
      }}
    >
      <div
        style={{
          padding: "22px 44px",
          borderRadius: 36,
          background: "rgba(5,15,70,.82)",
          border: "4px solid #ffe066",
          boxShadow: "0 0 50px rgba(255,224,102,.55)",
          fontFamily: SANS,
          fontWeight: 900,
          fontSize: 56,
          color: "#ffe066",
          textAlign: "center",
          lineHeight: 1.1,
        }}
      >
        ГОТОВО ✓<div style={{ fontSize: 40, color: "#fff" }}>вырезано 2,2 сек лишнего</div>
      </div>
    </div>
  );
};

const TopVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const { scale, flash } = useZoom();
  const stickers = STICKERS.map((s) => ({ s, from: toFrame(s.src) }));
  return (
    <>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${scale})`, transformOrigin: "40% 45%" }}>
        <Sequence from={0} durationInFrames={CUT_FRAMES}>
          <OffthreadVideo src={staticFile("primer-shlem-cut.mp4")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Sequence>
        <Sequence from={CUT_FRAMES}>
          <Freeze frame={CUT_FRAMES - 2}>
            <OffthreadVideo src={staticFile("primer-shlem-cut.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </Freeze>
        </Sequence>
      </div>
      <AbsoluteFill style={{ background: `rgba(255,255,255,${flash})` }} />
      <AbsoluteFill style={{ background: "linear-gradient(0deg,rgba(0,12,60,.78),rgba(0,12,60,.35) 28%,transparent 48%)" }} />
      {frame < CUT_FRAMES ? <Captions /> : null}
      {stickers.map(({ s, from }, i) => (
        <Sequence key={i} from={from} durationInFrames={Math.round(s.dur * FPS)}>
          <StickerView s={s} />
        </Sequence>
      ))}
    </>
  );
};

// Лента: что оставили из исходника, что вырезали.
const CutStrip: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - 26, fps, config: { damping: 14 } });
  const W = BOX_W;
  const x = (sec: number) => (sec / ORIG_DUR) * W;
  const head = Math.min(frame / fps, ORIG_DUR);
  const cuts = [
    [0, 0.32],
    [6.15, 6.58],
    [9.89, 11.3],
    [13.8, ORIG_DUR],
  ];
  return (
    <div style={{ position: "absolute", left: BOX_X, top: BOT_Y + BOX_H + 56, width: W, opacity: p, transform: `translateY(${(1 - p) * 40}px)` }}>
      <div style={{ position: "relative", height: 40, borderRadius: 20, background: "#1fd18a", overflow: "hidden", border: "3px solid rgba(255,255,255,.8)" }}>
        {cuts.map(([a, b], i) => (
          <div
            key={i}
            style={{
              position: "absolute",
              left: x(a),
              width: Math.max(x(b) - x(a), 6),
              top: 0,
              bottom: 0,
              background: "repeating-linear-gradient(45deg,#ff4d5e,#ff4d5e 8px,#c91f35 8px,#c91f35 16px)",
            }}
          />
        ))}
        <div style={{ position: "absolute", left: x(head) - 3, width: 6, top: 0, bottom: 0, background: "#fff", boxShadow: "0 0 12px #fff" }} />
      </div>
      <div style={{ display: "flex", justifyContent: "space-between", marginTop: 14, fontFamily: SANS, fontWeight: 900, fontSize: 32, color: "#fff", textShadow: "0 3px 10px rgba(0,10,70,.6)" }}>
        <span style={{ color: "#8bffd0" }}>оставил</span>
        <span style={{ color: "#ffb0b8" }}>вырезал запинки и паузы</span>
      </div>
    </div>
  );
};

export const BeforeAfter: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#07125f", overflow: "hidden" }}>
      <Background />
      <Title />
      <Frame y={TOP_Y} delay={10} glow>
        <TopVideo />
        {frame >= CUT_FRAMES ? <Badge /> : null}
      </Frame>
      <Frame y={BOT_Y} delay={18}>
        <Sequence from={0} durationInFrames={ORIG_FRAMES}>
          <OffthreadVideo
            src={staticFile("primer-shlem.mp4")}
            muted
            style={{ width: "100%", height: "100%", objectFit: "cover", filter: "saturate(.85)" }}
          />
        </Sequence>
      </Frame>
      <Label y={BOT_Y - 118} text="ORIGINAL" delay={36} />
      <CutStrip />
      {SFX.map((s, i) => (
        <Sequence key={i} from={Math.max(0, s.f)}>
          <Audio src={staticFile(`assets/sfx/${s.file}`)} volume={s.vol} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
