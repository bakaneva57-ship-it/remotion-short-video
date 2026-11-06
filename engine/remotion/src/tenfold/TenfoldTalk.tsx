// «Как Тенфолд Марк», разговорный формат: подписи по словам из размытия, жёлтый акцент, окна-macOS по смыслу, ник, финал.
// Спецификация (замеры читалки): knowledge/styles/tenfold.md. План: scripts/plans/tenfold_test.py → tenfold-test.json.
import React from "react";
import { loadFont as interTight } from "@remotion/google-fonts/InterTight";
import { loadFont as onest } from "@remotion/google-fonts/Onest";
import { loadFont as golos } from "@remotion/google-fonts/GolosText";
import { loadFont as manrope } from "@remotion/google-fonts/Manrope";
import { loadFont as unbounded } from "@remotion/google-fonts/Unbounded";
import { loadFont as montserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as rubik } from "@remotion/google-fonts/Rubik";
import { loadFont as nunito } from "@remotion/google-fonts/NunitoSans";
import { InsertView, type Insert } from "./inserts";
import {
  AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";

// шрифт ролика — выбор пользователя в Студии (plan.font, 6.11: применяется скриптом без Claude); грузится только выбранный
type Loader = (style: "normal", o: { weights: string[]; subsets: string[] }) => { fontFamily: string };
const FONTS: Record<string, Loader> = {
  "Inter Tight": interTight as Loader, Onest: onest as Loader, "Golos Text": golos as Loader, Manrope: manrope as Loader,
  Unbounded: unbounded as Loader, Montserrat: montserrat as Loader, Rubik: rubik as Loader, "Nunito Sans": nunito as Loader,
};
const loadFamily = (name?: string) => {
  const load = FONTS[name ?? ""] ?? FONTS["Inter Tight"];
  try {
    return load("normal", { weights: ["500", "600", "800", "900"], subsets: ["latin", "cyrillic"] }).fontFamily;
  } catch {  // у шрифта нет одного из весов — берём те, что есть
    return load("normal", { weights: ["600", "800"], subsets: ["latin", "cyrillic"] }).fontFamily;
  }
};
const FontCtx = React.createContext("sans-serif");
const useFamily = () => React.useContext(FontCtx);

export const TF_FPS = 30;
const WHITE = "#FDFBFB";
const YELLOW = "#F6E47E";
const LINE = 66;          // кегль белой подписи: мельче рефа (≈ 81 px) — «сделай субтитры суть меньше размером» (6.11)
const ACCENT = 96;        // кегль жёлтого акцента (у рефа ≈ 120 px)
const WORD_IN = 4;        // слово выходит из размытия за 4 кадра (0,13 с)
const WIN_IN = 7;         // окно проявляется за 7 кадров

type Word = { text: string; t: number; accent: boolean };
type Phrase = { from: number; to: number; accent: boolean; words: Word[]; y?: number };
type Win = {
  kind: "ticket" | "checklist" | "compare" | "timer" | "note" | "versus"; from: number; to: number; title: string;
  items?: [string, number][]; rows?: [string, number][]; verdict_at?: number; winner?: string; value?: string; photo?: string;
};
export type TenfoldPlan = {
  video: string; duration: number; phrases: Phrase[]; windows: Win[]; nick: { from: number; side: "left" | "right" }[];
  hook?: { text: string; from: number; to: number; cards: string[] }; end: { from: number; hold: number; account: string };
  inserts?: Insert[]; top_y?: number; font?: string;
  zone?: "auto" | "top";  // top — подписи всегда над головой (светлая одежда/фон на груди — белое не читается, Критик 6.11)
  music?: { src: string; volume: number };  // лёгкая музыка из медиатеки под речь (6.11)
  low?: boolean;  // окна и вставки меньше и внизу экрана — не на шею и грудь (6.11: «опустить в самый низ экрана», «чуть меньше»)
};

// звук появления по типу вставки (6.11: «звучки на появления вставок и субтитров некоторых»); громкость слышная, но под речью
// 6.11, круг 4: «оч громкие и шаблонные звучки», «звучки менее яркими» — короткие мягкие щелчки вместо тиканья/тревоги/свиста,
// громкость вдвое тише; «не нужно, чтобы звук длился дольше самой вставки» — звук обрезается по вставке с затуханием
const INSERT_SFX: Record<string, string> = {
  card: "pop-whoosh.mp3", screen: "pop-whoosh.mp3", beforeafter: "swish.wav", fan: "swish.wav", number: "click.wav",
  chart: "swish.wav", banned: "switch.wav", comment: "mouseclick.wav",
};
const SFX_VOL = 0.18;
const SFX_MAX = 0.8;  // с — звук появления не длиннее (и не длиннее самой вставки)
// «внизу и меньше»: масштаб вокруг низа прежней зоны окон (1500 px) и сдвиг вниз — низ окна ≈ 1670, верх ≈ 1240 (под грудью)
const LOW_SCALE = 0.8;
const LOW_SHIFT = 170;
const ACCENT_SFX = "text-whoosh-2.mp3";

const sec = (f: number, fps: number) => f / fps;
const ease = Easing.out(Easing.cubic);

// ---------- подписи ----------
const WordIn: React.FC<{ w: Word; size: number; color: string }> = ({ w, size, color }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [w.t * fps, w.t * fps + WORD_IN], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <span style={{ display: "inline-block", opacity: p, filter: `blur(${(1 - p) * 9}px)`, transform: `scale(${0.9 + 0.1 * p})`,
      color, fontSize: size, marginRight: size * 0.22 }}>{w.text}</span>
  );
};

const Caption: React.FC<{ p: Phrase; y: number; fade: number }> = ({ p, y, fade }) => {
  const fontFamily = useFamily();
  const white = p.words.filter((w) => !w.accent);
  const yellow = p.words.filter((w) => w.accent);
  const line: React.CSSProperties = { display: "flex", justifyContent: "center", flexWrap: "wrap", lineHeight: 1.0 };
  return (
    // сверху блок растёт вниз от y (две строки не уходят в верхнюю зону Reels, Критик 6.11); снизу — по центру, как было
    <div style={{ position: "absolute", left: 60, right: 60, top: y < 0.4 ? y * 1920 - LINE / 2 : y * 1920, transform: y < 0.4 ? undefined : "translateY(-50%)", fontFamily, opacity: fade,
      letterSpacing: "-0.045em", textAlign: "center",
      // тень гуще (6.11: белое на светлой стене/футболке читалось плохо): ореол + плотная близкая тень
      textShadow: "0 0 28px rgba(0,0,0,0.75), 0 0 10px rgba(0,0,0,0.55), 0 2px 6px rgba(0,0,0,0.85)" }}>
      {white.length > 0 && <div style={{ ...line, fontWeight: 800 }}>{white.map((w, i) => <WordIn key={i} w={w} size={LINE} color={WHITE} />)}</div>}
      {yellow.length > 0 && <div style={{ ...line, fontWeight: 900, marginTop: white.length ? 4 : 0 }}>
        {yellow.map((w, i) => <WordIn key={i} w={w} size={ACCENT} color={YELLOW} />)}</div>}
    </div>
  );
};

// ---------- окна в стиле macOS ----------
const Check: React.FC<{ at: number; ok?: boolean; ask?: boolean }> = ({ at, ok = true, ask }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [at * fps, at * fps + 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <span style={{ width: 40, height: 40, borderRadius: 20, display: "inline-flex", alignItems: "center", justifyContent: "center",
      background: p > 0 ? (ask ? "#F2A93B" : ok ? "#2FB463" : "#E5484D") : "transparent", border: p > 0 ? "none" : "3px solid #C9C9C4",
      color: "white", fontSize: 26, fontWeight: 800, transform: `scale(${0.6 + 0.4 * p})`, flex: "none" }}>{p > 0 ? (ask ? "?" : ok ? "✓" : "✕") : ""}</span>
  );
};

const Row: React.FC<{ children: React.ReactNode; at?: number }> = ({ children, at }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = at === undefined ? 1 : interpolate(frame, [at * fps, at * fps + 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (at !== undefined && frame < at * fps) return null;  // пункт «печатается» в момент слова, до этого места не занимает
  return <div style={{ display: "flex", alignItems: "center", gap: 14, padding: "12px 4px", borderTop: "1px solid #ECECE8", opacity: p,
    transform: `translateY(${(1 - p) * 10}px)` }}>{children}</div>;
};

const WinBody: React.FC<{ w: Win }> = ({ w }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const text: React.CSSProperties = { fontSize: 36, fontWeight: 600, color: "#1F1F1D" };
  if (w.kind === "ticket") {
    const go = interpolate(frame, [(w.from + 0.3) * fps, (w.from + 1.6) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
    return (
      <div style={{ padding: "16px 26px 22px", display: "grid", gridTemplateColumns: "300px 1fr", gap: 22, alignItems: "center" }}>
        <svg width={300} height={170} viewBox="0 0 300 170" style={{ background: "#E8F0EA", borderRadius: 16 }}>
          <path d="M0 120 C60 110 90 140 150 130 S260 150 300 135 L300 170 L0 170Z" fill="#BFD8F2" />
          <path d="M40 60 C110 30 170 110 255 80" fill="none" stroke="#C9CCC4" strokeWidth={10} strokeLinecap="round" />
          <path d="M40 60 C110 30 170 110 255 80" fill="none" stroke="#2F7DF6" strokeWidth={10} strokeLinecap="round" strokeDasharray={260} strokeDashoffset={260 * (1 - go)} />
          <circle cx={40} cy={60} r={12} fill="#1F1F1D" /><circle cx={255} cy={80} r={12} fill="#E5484D" />
          <text x={22} y={32} fontSize={20} fontWeight={700} fill="#1F1F1D">✈ аэропорт</text>
          <text x={200} y={118} fontSize={20} fontWeight={700} fill="#1F1F1D">моё место</text>
        </svg>
        <div>
          <div style={{ ...text, fontSize: 40, lineHeight: 1.1 }}>🚌 автобус</div>
          <div style={{ marginTop: 16 }}><span style={{ background: "#E9F7EE", color: "#1C8C4A", fontSize: 28, fontWeight: 800, padding: "8px 16px", borderRadius: 14 }}>✓ билет куплен</span></div>
        </div>
      </div>
    );
  }
  if (w.kind === "checklist" || w.kind === "note") {
    return (
      <div style={{ padding: "6px 26px 14px", display: "grid", gridTemplateColumns: (w.items ?? []).length > 3 ? "1fr 1fr" : "1fr", columnGap: 24 }}>
        {(w.items ?? []).map(([label, at], i) => (
          <Row key={i} at={at - 0.15}><Check at={at} ask={w.kind === "note"} /><span style={text}>{label}</span></Row>
        ))}
      </div>
    );
  }
  if (w.kind === "versus") {
    const show = w.items && frame >= (w.items[1][1] - 0.15) * fps;
    return (
      <div style={{ padding: "6px 26px 16px", display: "grid", gridTemplateColumns: "1fr 330px", gap: 20, alignItems: "center" }}>
        <div>
          {(w.items ?? []).map(([label, at], i) => (
            <Row key={i} at={at - 0.15}><Check at={at} ok={i > 0} /><span style={{ ...text, fontSize: 32, fontWeight: i > 0 ? 800 : 600 }}>{label}</span></Row>
          ))}
        </div>
        {w.photo && <Img src={staticFile(w.photo)} style={{ width: 330, height: 220, objectFit: "cover", borderRadius: 16, opacity: show ? 1 : 0.0 }} />}
      </div>
    );
  }
  if (w.kind === "compare") {
    const v = w.verdict_at ?? w.to;
    const after = frame >= v * fps;
    return (
      <div style={{ padding: "6px 26px 14px", display: "grid", gridTemplateColumns: "1fr 1fr", columnGap: 24 }}>
        {(w.rows ?? []).map(([label, at], i) => (
          <Row key={i} at={at}><Check at={v} ok={false} /><span style={{ ...text, fontSize: 32, whiteSpace: "nowrap" }}>{label}</span>
            <span style={{ marginLeft: "auto", fontSize: 24, color: "#E5484D", fontWeight: 800, whiteSpace: "nowrap", opacity: after ? 1 : 0 }}>не так</span></Row>
        ))}
        <Row at={v}><Check at={v + 0.05} /><span style={{ ...text, fontSize: 44, fontWeight: 900 }}>{w.winner}</span>
          <span style={{ marginLeft: "auto", fontSize: 28, color: "#1C8C4A", fontWeight: 900, whiteSpace: "nowrap" }}>как дома</span></Row>
      </div>
    );
  }
  // timer
  return (
    <div style={{ padding: "18px 30px 30px", display: "flex", alignItems: "center", gap: 26 }}>
      <span style={{ fontSize: 64 }}>⏱</span>
      <div><div style={{ fontSize: 26, color: "#8A8A85", fontWeight: 600 }}>Дорога</div>
        <div style={{ fontSize: 72, fontWeight: 800, color: "#1F1F1D", letterSpacing: "-0.03em" }}>{w.value}</div></div>
    </div>
  );
};

const MacWindow: React.FC<{ w: Win }> = ({ w }) => {
  const fontFamily = useFamily();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [w.from * fps, w.from * fps + WIN_IN], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <div style={{ position: "absolute", left: 97, width: 886, bottom: 420, opacity: p, transform: `translateY(${(1 - p) * 26}px) scale(${0.92 + 0.08 * p})`,
      transformOrigin: "50% 100%", background: "rgba(250,250,248,0.97)", borderRadius: 22, overflow: "hidden", fontFamily,
      boxShadow: "0 18px 50px rgba(0,0,0,0.35)" }}>
      <div style={{ height: 50, display: "flex", alignItems: "center", gap: 10, padding: "0 18px", borderBottom: "1px solid #E6E6E1", background: "#F2F2EF" }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((c) => <span key={c} style={{ width: 15, height: 15, borderRadius: 8, background: c }} />)}
        <span style={{ marginLeft: 14, fontSize: 24, fontWeight: 600, color: "#55554F" }}>{w.title}</span>
      </div>
      <WinBody w={w} />
    </div>
  );
};

// ---------- ник, хук, финал ----------
const InstaGlyph: React.FC<{ size: number; color?: string; gradient?: boolean }> = ({ size, color = "white", gradient }) => (
  <svg width={size} height={size} viewBox="0 0 24 24">
    {gradient && <defs><linearGradient id="ig" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stopColor="#FEDA75" /><stop offset="0.35" stopColor="#FA7E1E" />
      <stop offset="0.6" stopColor="#D62976" /><stop offset="1" stopColor="#4F5BD5" /></linearGradient></defs>}
    <rect x="2.5" y="2.5" width="19" height="19" rx="5.5" fill="none" stroke={gradient ? "url(#ig)" : color} strokeWidth="2" />
    <circle cx="12" cy="12" r="4.3" fill="none" stroke={gradient ? "url(#ig)" : color} strokeWidth="2" />
    <circle cx="17.4" cy="6.6" r="1.3" fill={gradient ? "#D62976" : color} />
  </svg>
);

const Nick: React.FC<{ plan: TenfoldPlan }> = ({ plan }) => {
  const fontFamily = useFamily();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame, fps);
  const cur = [...plan.nick].reverse().find((n) => t >= n.from) ?? plan.nick[0];
  if (!cur || !plan.end.account || t >= plan.end.from || t < (plan.hook?.to ?? 0)) return null;  // ник выключен (6.11): nick [] или account ""  // на хуке справа и слева карточки — ник ждёт
  const left = cur.side === "left";
  return (
    <div style={{ position: "absolute", top: 600, [left ? "left" : "right"]: 46, display: "flex", flexDirection: "column", alignItems: "center",
      gap: 6, fontFamily, filter: "drop-shadow(0 2px 6px rgba(0,0,0,0.45))" }}>
      <InstaGlyph size={46} />
      <span style={{ fontSize: 24, fontWeight: 800, color: "white", letterSpacing: "0.01em" }}>{plan.end.account}</span>
    </div>
  );
};

const Hook: React.FC<{ plan: TenfoldPlan }> = ({ plan }) => {
  const fontFamily = useFamily();
  const frame = useCurrentFrame();
  if (!plan.hook) return null;
  const p = interpolate(frame, [0, 6], [0.6, 1], { extrapolateRight: "clamp", easing: ease });
  const card: React.CSSProperties = { position: "absolute", width: 260, height: 450, borderRadius: 22, overflow: "hidden", border: "6px solid white",
    boxShadow: "0 12px 30px rgba(0,0,0,0.4)" };
  return (
    <>
      <div style={{ position: "absolute", top: 110, width: "100%", textAlign: "center", fontFamily, fontWeight: 900, fontSize: 150,
        letterSpacing: "-0.05em", color: YELLOW, textShadow: "0 4px 18px rgba(0,0,0,0.4)" }}>{plan.hook.text}</div>
      {plan.hook.cards.slice(0, 2).map((c, i) => (
        <div key={c} style={{ ...card, top: 480 + i * 40,  /* ниже цифры-хука (top 270, 190 px) — не наезжает (6.11) */ [i ? "right" : "left"]: 30, transform: `rotate(${i ? 8 : -8}deg) scale(${p})` }}>
          <Img src={staticFile(c)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
      ))}
    </>
  );
};

const End: React.FC<{ plan: TenfoldPlan }> = ({ plan }) => {
  const fontFamily = useFamily();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f0 = plan.end.from * fps;
  const dark = interpolate(frame, [f0, f0 + 15], [0, 0.7], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const glyph = interpolate(frame, [f0 + 6, f0 + 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const color = interpolate(frame, [f0 + 22, f0 + 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (!plan.end.account) return <AbsoluteFill style={{ background: `rgba(0,0,0,${dark})` }} />;  // без ника — просто затемнение (6.11)
  return (
    <AbsoluteFill style={{ background: `rgba(0,0,0,${dark})`, alignItems: "center", justifyContent: "flex-start", paddingTop: 1120, fontFamily }}>
      <div style={{ opacity: glyph, transform: `scale(${0.85 + 0.15 * glyph})`, position: "relative", width: 150, height: 150 }}>
        <div style={{ position: "absolute", opacity: 1 - color }}><InstaGlyph size={150} /></div>
        <div style={{ position: "absolute", opacity: color }}><InstaGlyph size={150} gradient /></div>
      </div>
      <div style={{ marginTop: 26, opacity: glyph, color: "white", fontSize: 40, fontWeight: 800, letterSpacing: "0.02em" }}>{plan.end.account}</div>
    </AbsoluteFill>
  );
};

// жёлтые фразы со звуком: не ближе 0,5 с к появлению вставки/окна (два звука разом — каша) и не чаще раза в 3 с
const accentSfx = (plan: TenfoldPlan) => {
  const busy = [...plan.windows.map((w) => w.from), ...(plan.inserts ?? []).map((i) => i.from)];
  const out: number[] = [];
  for (const p of plan.phrases) {
    if (p.accent && busy.every((b) => Math.abs(b - p.from) > 0.5) && (out.length === 0 || p.from - out[out.length - 1] >= 3)) out.push(p.from);
  }
  return out;
};

// на месте при plan.low: вставка на весь экран и цифра-хук наверху (она и так не на груди)
const fixedIns = (i: Insert) => i.kind === "full" || (i.kind === "number" && (i.top ?? 120) < 600);

// веер только опускаем: его карточки и так ≈ 300 px, мельче 400 px нельзя (правило 29.10, Проверяющий 6.11)
const lowStyle = (plan: TenfoldPlan, keepSize: boolean): React.CSSProperties | undefined => !plan.low ? undefined
  : keepSize ? { transform: `translateY(${LOW_SHIFT - 40}px)` }
  : { transform: `translateY(${LOW_SHIFT}px) scale(${LOW_SCALE})`, transformOrigin: "50% 1500px" };

// ---------- сборка ----------
export const tenfoldFrames = (plan: TenfoldPlan) => Math.round((plan.duration + plan.end.hold) * TF_FPS);

export const TenfoldTalk: React.FC<{ plan: TenfoldPlan }> = ({ plan }) => {
  const [fontFamily] = React.useState(() => loadFamily(plan.font));  // как useState(() => delayRender()) — один раз
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame, fps);
  const videoFrames = Math.floor(plan.duration * fps) - 1;
  const total = Math.max(40, Math.round((plan.duration + plan.end.hold) * fps));
  const win = plan.windows.find((w) => t >= w.from && t < w.to)
    ?? plan.windows.find((w) => t >= w.to && t < w.to + ((plan.inserts ?? []).some((i) => Math.abs(i.from - w.to) < 0.15) ? 0.3 : 0));
  const phrase = plan.phrases.find((p) => t >= p.from && t < p.to);
  // вставки встык: прежняя держится под новой, пока та проявляется (0,3 с) — без кадра «голого» фона (моргание, Критик 6.11)
  // то же для окон-чек-листов: стык «окно → вставка» и «вставка → окно» (Критик 6.11: моргание на 11,3 и 19,2)
  const all = plan.inserts ?? [];
  const starts = [...all.map((i) => i.from), ...plan.windows.map((w) => w.from)];
  const hold = (end: number) => (starts.some((s) => Math.abs(s - end) < 0.15) ? 0.3 : 0);
  // крупное число не держим под новой вставкой: текст на тексте (Критик 6.11, 8,35 «Блога»)
  const ins = all.filter((i) => t >= i.from && t < i.to + (i.kind === "number" ? 0 : hold(i.to)));
  // низ кадра занят (окно или вставка, кроме цифры-хука наверху и вставки на весь экран) хоть в какой-то момент фразы → подпись над
  // головой на всю фразу (6.11, «0:04 вставки закрывают субтитры»: веер выезжал посреди фразы, начатой внизу)
  const lowBusy = (a: number, b: number) => plan.windows.some((w) => w.from < b && w.to > a + 0.05)
    || (plan.inserts ?? []).some((i) => !(i.kind === "number" && (i.top ?? 120) < 600) && i.kind !== "full" && i.from < b && i.to > a + 0.05);
  const winAtStart = phrase && lowBusy(phrase.from, phrase.to);
  const fade = interpolate(t, [plan.end.from, plan.end.from + 0.3], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // подпись: ниже подбородка (70 %); когда окно внизу — наверх над головой (16 %), как у автора («questions.», «thousands»)
  const y = winAtStart || plan.zone === "top" ? (plan.top_y ?? 0.19) : (phrase?.y ?? 0.705);  // над головой — по лицу ролика (кепка, волосы)
  return (
    <FontCtx.Provider value={fontFamily}>
    <AbsoluteFill style={{ background: "black" }}>
      <OffthreadVideo src={staticFile(plan.video)} />
      <Sequence from={videoFrames}><OffthreadVideo src={staticFile(plan.video)} muted startFrom={videoFrames - Math.round(plan.end.hold * fps)} /></Sequence>
      {plan.hook && t < plan.hook.to && <Hook plan={plan} />}
      {ins.filter(fixedIns).map((i) => <InsertView key={`${i.kind}${i.from}`} ins={i} font={fontFamily} />)}
      {ins.filter((i) => !fixedIns(i)).map((i) => (
        <AbsoluteFill key={`${i.kind}${i.from}`} style={lowStyle(plan, i.kind === "fan")}><InsertView ins={i} font={fontFamily} /></AbsoluteFill>))}
      {win && <AbsoluteFill style={lowStyle(plan, false)}><MacWindow key={win.from} w={win} /></AbsoluteFill>}
      {t >= plan.end.from && <End plan={plan} />}
      {phrase && fade > 0 && <Caption key={phrase.from} p={phrase} y={y} fade={fade} />}
      <Nick plan={plan} />
      {plan.music && (
        // затухание последние 0,6 с ролика (без финального хвоста конец = последнее слово, hold 0)
        <Audio src={staticFile(plan.music.src)} volume={(f) => plan.music!.volume
          * interpolate(f, [0, 20, total - 18, total], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />)}
      {[...plan.windows.map((w) => ({ f: w.from, to: w.to, src: "pop-whoosh.mp3" })),
        ...(plan.inserts ?? []).map((i) => ({ f: i.from, to: i.to, src: INSERT_SFX[i.kind] ?? "pop-whoosh.mp3" }))].map(({ f, to, src }) => {
        const d = Math.max(4, Math.round(Math.min(SFX_MAX, to - f) * fps));
        return <Sequence key={`s${f}`} from={Math.round(f * fps)} durationInFrames={d}><Audio src={staticFile(`assets/sfx/${src}`)}
          volume={(x) => SFX_VOL * interpolate(x, [d - 5, d], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} /></Sequence>;
      })}
      {accentSfx(plan).map((a) => (
        <Sequence key={`a${a}`} from={Math.round(a * fps)} durationInFrames={30}><Audio src={staticFile(`assets/sfx/${ACCENT_SFX}`)} volume={SFX_VOL * 0.6} /></Sequence>
      ))}
      {plan.windows.flatMap((w) => [...(w.items ?? []).map(([, a]) => a), ...(w.verdict_at ? [w.verdict_at] : [])]).map((a) => (
        <Sequence key={`c${a}`} from={Math.round(a * fps)} durationInFrames={15}><Audio src={staticFile("assets/sfx/glass-pop.mp3")} volume={0.14} /></Sequence>
      ))}
      {plan.end.account && <Sequence from={Math.round(plan.end.from * fps)} durationInFrames={30}><Audio src={staticFile("assets/sfx/swish.wav")} volume={0.2} /></Sequence>}
    </AbsoluteFill>
    </FontCtx.Provider>
  );
};
