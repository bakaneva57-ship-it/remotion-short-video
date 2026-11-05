// «Как Тенфолд Марк», разговорный формат: подписи по словам из размытия, жёлтый акцент, окна-macOS по смыслу, ник, финал.
// Спецификация (замеры читалки): knowledge/styles/tenfold.md. План: scripts/plans/tenfold_test.py → tenfold-test.json.
import React from "react";
import { loadFont } from "@remotion/google-fonts/InterTight";
import {
  AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";

const { fontFamily } = loadFont("normal", { weights: ["500", "600", "800", "900"], subsets: ["latin", "cyrillic"] });

export const TF_FPS = 30;
const WHITE = "#FDFBFB";
const YELLOW = "#F6E47E";
const LINE = 84;          // кегль белой подписи (высота строки у рефа ≈ 81 px)
const ACCENT = 122;       // кегль жёлтого акцента (≈ 120 px)
const WORD_IN = 4;        // слово выходит из размытия за 4 кадра (0,13 с)
const WIN_IN = 7;         // окно проявляется за 7 кадров

type Word = { text: string; t: number; accent: boolean };
type Phrase = { from: number; to: number; accent: boolean; words: Word[]; y?: number };
type Win = {
  kind: "ticket" | "checklist" | "compare" | "timer" | "note" | "versus"; from: number; to: number; title: string;
  items?: [string, number][]; rows?: [string, number][]; verdict_at?: number; winner?: string; value?: string;
};
export type TenfoldPlan = {
  video: string; duration: number; phrases: Phrase[]; windows: Win[]; nick: { from: number; side: "left" | "right" }[];
  hook: { text: string; from: number; to: number; cards: string[] }; end: { from: number; hold: number; account: string };
};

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

const Caption: React.FC<{ p: Phrase; y: number }> = ({ p, y }) => {
  const white = p.words.filter((w) => !w.accent);
  const yellow = p.words.filter((w) => w.accent);
  const line: React.CSSProperties = { display: "flex", justifyContent: "center", flexWrap: "wrap", lineHeight: 1.0 };
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: y * 1920, transform: "translateY(-50%)", fontFamily,
      letterSpacing: "-0.045em", textAlign: "center",
      textShadow: y < 0.4 ? "0 0 22px rgba(0,0,0,0.55), 0 3px 10px rgba(0,0,0,0.6)" : "0 3px 14px rgba(0,0,0,0.38)" }}>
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
  const p = at === undefined ? 1 : interpolate(frame, [at * fps - 2, at * fps + 4], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (at !== undefined && frame < at * fps - 2) return null;  // пункт «печатается» в момент слова, до этого места не занимает
  return <div style={{ display: "flex", alignItems: "center", gap: 18, padding: "14px 4px", borderTop: "1px solid #ECECE8", opacity: p,
    transform: `translateY(${(1 - p) * 10}px)` }}>{children}</div>;
};

const WinBody: React.FC<{ w: Win }> = ({ w }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const text: React.CSSProperties = { fontSize: 36, fontWeight: 600, color: "#1F1F1D" };
  if (w.kind === "ticket") {
    return (
      <div style={{ padding: "22px 30px 28px" }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div style={{ ...text, fontSize: 44 }}>Аэропорт</div>
          <div style={{ fontSize: 40, color: "#8A8A85" }}>🚌 ⟶</div>
          <div style={{ ...text, fontSize: 44 }}>моё место</div>
        </div>
        <div style={{ marginTop: 18 }}>
          <span style={{ background: "#E9F7EE", color: "#1C8C4A", fontSize: 30, fontWeight: 800, padding: "8px 18px", borderRadius: 14 }}>✓ Билет куплен</span>
        </div>
      </div>
    );
  }
  if (w.kind === "checklist" || w.kind === "note") {
    return (
      <div style={{ padding: "6px 30px 16px" }}>
        {(w.items ?? []).map(([label, at], i) => (
          <Row key={i} at={at - 0.15}><Check at={at} ask={w.kind === "note"} /><span style={text}>{label}</span></Row>
        ))}
      </div>
    );
  }
  if (w.kind === "versus") {
    return (
      <div style={{ padding: "6px 30px 16px" }}>
        {(w.items ?? []).map(([label, at], i) => (
          <Row key={i} at={at - 0.15}><Check at={at} ok={i > 0} /><span style={{ ...text, fontWeight: i > 0 ? 800 : 600 }}>{label}</span></Row>
        ))}
      </div>
    );
  }
  if (w.kind === "compare") {
    const v = w.verdict_at ?? w.to;
    const after = frame >= v * fps;
    return (
      <div style={{ padding: "6px 30px 16px" }}>
        {(w.rows ?? []).map(([label, at], i) => (
          <Row key={i} at={at}><Check at={v} ok={false} /><span style={text}>{label}</span>
            <span style={{ marginLeft: "auto", fontSize: 30, color: "#E5484D", fontWeight: 800, opacity: after ? 1 : 0 }}>не так</span></Row>
        ))}
        <Row at={v}><Check at={v + 0.05} /><span style={{ ...text, fontSize: 44, fontWeight: 900 }}>{w.winner}</span>
          <span style={{ marginLeft: "auto", fontSize: 34, color: "#1C8C4A", fontWeight: 900 }}>как дома</span></Row>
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
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(frame, [w.from * fps, w.from * fps + WIN_IN], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  return (
    <div style={{ position: "absolute", left: 97, width: 886, top: 1350, opacity: p, transform: `translateY(${(1 - p) * 26}px) scale(${0.92 + 0.08 * p})`,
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
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame, fps);
  const cur = [...plan.nick].reverse().find((n) => t >= n.from) ?? plan.nick[0];
  if (t >= plan.end.from || t < plan.hook.to) return null;  // на хуке справа и слева карточки — ник ждёт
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
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, 6], [0, 1], { extrapolateRight: "clamp", easing: ease });
  return (
    <>
      <div style={{ position: "absolute", top: 120, width: "100%", textAlign: "center", fontFamily, fontWeight: 900, fontSize: 150,
        letterSpacing: "-0.05em", color: YELLOW, textShadow: "0 4px 18px rgba(0,0,0,0.4)", opacity: p, filter: `blur(${(1 - p) * 8}px)` }}>
        {plan.hook.text}</div>
      {plan.hook.cards.map((c, i) => (
        <Img key={c} src={staticFile(c)} style={{ position: "absolute", top: 380 + i * 40, [i ? "right" : "left"]: 40, width: 220, borderRadius: 22,
          border: "6px solid white", boxShadow: "0 12px 30px rgba(0,0,0,0.4)", opacity: p,
          transform: `rotate(${i ? 8 : -8}deg) translateY(${(1 - p) * 30}px)` }} />
      ))}
    </>
  );
};

const End: React.FC<{ plan: TenfoldPlan }> = ({ plan }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const f0 = plan.end.from * fps;
  const dark = interpolate(frame, [f0, f0 + 15], [0, 0.7], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const glyph = interpolate(frame, [f0 + 6, f0 + 16], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const color = interpolate(frame, [f0 + 22, f0 + 34], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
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

// ---------- сборка ----------
export const tenfoldFrames = (plan: TenfoldPlan) => Math.round((plan.duration + plan.end.hold) * TF_FPS);

export const TenfoldTalk: React.FC<{ plan: TenfoldPlan }> = ({ plan }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = sec(frame, fps);
  const videoFrames = Math.floor(plan.duration * fps) - 1;
  const win = plan.windows.find((w) => t >= w.from && t < w.to);
  const phrase = plan.phrases.find((p) => t >= p.from && t < p.to);
  // подпись: ниже подбородка (70 %); когда окно внизу — наверх над головой (16 %), как у автора («questions.», «thousands»)
  const y = win ? 0.16 : (phrase?.y ?? 0.705);
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <OffthreadVideo src={staticFile(plan.video)} />
      <Sequence from={videoFrames}><OffthreadVideo src={staticFile(plan.video)} muted startFrom={videoFrames - Math.round(plan.end.hold * fps)} /></Sequence>
      {t < plan.hook.to && <Hook plan={plan} />}
      {win && <MacWindow key={win.from} w={win} />}
      {t >= plan.end.from && <End plan={plan} />}
      {phrase && <Caption key={phrase.from} p={phrase} y={y} />}
      <Nick plan={plan} />
      {plan.windows.map((w) => (
        <Sequence key={w.from} from={Math.round(w.from * fps)} durationInFrames={20}><Audio src={staticFile("assets/sfx/click.wav")} volume={0.22} /></Sequence>
      ))}
      {plan.windows.flatMap((w) => [...(w.items ?? []).map(([, a]) => a), ...(w.verdict_at ? [w.verdict_at] : [])]).map((a) => (
        <Sequence key={`c${a}`} from={Math.round(a * fps)} durationInFrames={15}><Audio src={staticFile("assets/sfx/glass-pop.mp3")} volume={0.14} /></Sequence>
      ))}
      <Sequence from={Math.round(plan.end.from * fps)} durationInFrames={30}><Audio src={staticFile("assets/sfx/swish.wav")} volume={0.2} /></Sequence>
    </AbsoluteFill>
  );
};
