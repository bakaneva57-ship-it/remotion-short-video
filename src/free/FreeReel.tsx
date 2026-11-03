import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, Loop, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";

// «Свободный» монтаж для экспериментов 31.10.2026 (смешной, грустный, «заложник», детский): правила «как Ната» здесь сняты
// разрешением пользователя. Всё задаётся планом: камера (зум/тряска), цветокор, вставки где угодно, подписи тремя стилями, звуки, музыка.
const unbounded = loadUnbounded("normal", { weights: ["800"], subsets: ["cyrillic", "latin"] });
const playfair = loadPlayfair("italic", { weights: ["600"], subsets: ["cyrillic", "latin"] });
const MONO = "Menlo, Monaco, monospace";

export const FREE_FPS = 30;
const S = (t: number) => Math.round(t * FREE_FPS);

export type Box = { readonly left: number; readonly top: number; readonly width: number; readonly height: number };
export type FreeItem = {
  readonly from: number;
  readonly to: number;
  readonly kind: "video" | "image" | "text" | "term";
  readonly src?: string;
  readonly text?: string; // text: надпись-наклейка; term: строки через \n
  readonly box?: Box; // по умолчанию на весь экран
  readonly rotate?: number;
  readonly enter?: "pop" | "left" | "right" | "drop" | "fade" | "none";
  readonly wobble?: number; // качание градусов в такт (детский/смешной)
  readonly loopFrames?: number;
  readonly fit?: "cover" | "contain";
  readonly border?: string; // рамка (CSS)
  readonly bg?: string;
  readonly color?: string;
  readonly size?: number; // кегль текста
  readonly z?: number;
  readonly opacity?: number;
  readonly filter?: string;
  readonly mute?: boolean;
  readonly shadow?: boolean;
};
export type CamKey = { readonly from: number; readonly to: number; readonly s0: number; readonly s1: number; readonly x?: number; readonly y?: number; readonly shake?: number };
export type Grade = { readonly from: number; readonly to: number; readonly filter: string };
export type CapLine = { readonly from: number; readonly to: number; readonly text: string; readonly hi?: readonly number[] };
export type FreePlan = {
  readonly video: string;
  readonly end: number;
  readonly captions: { readonly style: "pop" | "sad" | "term" | "kid"; readonly lines: readonly CapLine[]; readonly bottom?: number; readonly colors?: readonly string[] };
  readonly grade?: readonly Grade[];
  readonly camera?: readonly CamKey[];
  readonly vignette?: { readonly from: number; readonly to: number; readonly strength: number }[];
  readonly letterbox?: { readonly from: number; readonly to: number }[];
  readonly flashes?: { readonly at: number; readonly dur?: number; readonly color: string }[];
  readonly items: readonly FreeItem[];
  readonly sfx?: { readonly at: number; readonly src: string; readonly volume?: number; readonly maxSec?: number }[];
  readonly music?: { readonly src: string; readonly volume: number; readonly from?: number; readonly startAt?: number };
  readonly hud?: "rec"; // камера наблюдения: REC и время (для «заложника»)
};

const useT = () => useCurrentFrame() / FREE_FPS;

const Base: React.FC<{ readonly plan: FreePlan }> = ({ plan }) => {
  const t = useT();
  const frame = useCurrentFrame();
  const cam = plan.camera?.find((c) => t >= c.from && t < c.to);
  let scale = 1;
  let tx = 0;
  let ty = 0;
  if (cam) {
    const k = interpolate(t, [cam.from, cam.to], [0, 1]);
    scale = cam.s0 + (cam.s1 - cam.s0) * k;
    if (cam.shake) {
      tx = Math.sin(frame * 2.3) * cam.shake + Math.sin(frame * 5.1) * cam.shake * 0.5;
      ty = Math.cos(frame * 2.9) * cam.shake;
    }
  }
  const g = plan.grade?.find((x) => t >= x.from && t < x.to);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <OffthreadVideo
        src={staticFile(plan.video)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
          transformOrigin: `${(cam?.x ?? 0.5) * 100}% ${(cam?.y ?? 0.4) * 100}%`,
          filter: g?.filter,
        }}
      />
    </AbsoluteFill>
  );
};

const Item: React.FC<{ readonly item: FreeItem }> = ({ item }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const enterKind = item.enter ?? "pop";
  const p = spring({ frame, fps, config: { damping: 11, stiffness: 190 }, durationInFrames: 14 });
  const outK = interpolate(frame, [durationInFrames - 6, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const box = item.box ?? { left: 0, top: 0, width: 1080, height: 1920 };
  let tr = "";
  let op = 1;
  if (enterKind === "pop") tr = `scale(${0.3 + 0.7 * p})`;
  if (enterKind === "left") tr = `translateX(${(1 - p) * -700}px)`;
  if (enterKind === "right") tr = `translateX(${(1 - p) * 700}px)`;
  if (enterKind === "drop") tr = `translateY(${(1 - p) * -900}px)`;
  if (enterKind === "fade") op = interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" });
  if (enterKind !== "none") op = Math.min(op, interpolate(p, [0, 0.25], [0, 1], { extrapolateRight: "clamp" }));
  const wob = item.wobble ? Math.sin(frame * 0.5) * item.wobble : 0;
  const rot = (item.rotate ?? 0) + wob;
  let content: React.ReactNode = null;
  if (item.kind === "video" && item.src) {
    const v = <OffthreadVideo src={staticFile(item.src)} muted={item.mute !== false} style={{ width: "100%", height: "100%", objectFit: item.fit ?? "cover" }} />;
    content = item.loopFrames ? <Loop durationInFrames={item.loopFrames}>{v}</Loop> : v;
  } else if (item.kind === "image" && item.src) {
    content = <Img src={staticFile(item.src)} style={{ width: "100%", height: "100%", objectFit: item.fit ?? "contain" }} />;
  } else if (item.kind === "text") {
    content = (
      <div
        style={{
          width: "100%",
          height: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          textAlign: "center",
          fontFamily: unbounded.fontFamily,
          fontSize: item.size ?? 90,
          lineHeight: 1.05,
          color: item.color ?? "#fff",
          whiteSpace: "pre-line",
          WebkitTextStroke: "8px #000",
          paintOrder: "stroke fill",
          textShadow: "0 8px 0 rgba(0,0,0,0.35)",
        }}
      >
        {item.text}
      </div>
    );
  } else if (item.kind === "term") {
    const lines = (item.text ?? "").split("\n");
    const shown = Math.min(lines.length, Math.floor(frame / 9) + 1);
    content = (
      <div style={{ width: "100%", height: "100%", background: "#0b0b0d", color: "#e6e6e6", fontFamily: MONO, fontSize: item.size ?? 32, padding: "22px 26px", lineHeight: 1.45, whiteSpace: "pre-wrap" }}>
        <div style={{ display: "flex", gap: 10, marginBottom: 14 }}>
          {["#ff5f57", "#febc2e", "#28c840"].map((c) => (
            <div key={c} style={{ width: 20, height: 20, borderRadius: 10, background: c }} />
          ))}
        </div>
        {lines.slice(0, shown).map((l, i) => (
          <div key={i} style={{ color: l.startsWith(">") ? "#ff7a45" : l.startsWith("✓") ? "#5fd35f" : l.startsWith("✗") || l.startsWith("ERROR") ? "#ff5f57" : "#e6e6e6" }}>
            {l}
          </div>
        ))}
      </div>
    );
  }
  return (
    <div
      style={{
        position: "absolute",
        left: box.left,
        top: box.top,
        width: box.width,
        height: box.height,
        overflow: item.kind === "text" ? "visible" : "hidden",
        border: item.border,
        borderRadius: item.border ? 18 : 0,
        background: item.bg,
        boxShadow: item.shadow === false || item.kind === "text" ? undefined : "0 14px 40px rgba(0,0,0,0.45)",
        transform: `${tr} rotate(${rot}deg)`,
        opacity: Math.min(op, outK) * (item.opacity ?? 1),
        filter: item.filter,
        zIndex: item.z ?? 5,
      }}
    >
      {content}
    </div>
  );
};

const FONT: Record<string, string> = { pop: unbounded.fontFamily, kid: unbounded.fontFamily, sad: playfair.fontFamily, term: MONO };

const Captions: React.FC<{ readonly plan: FreePlan }> = ({ plan }) => {
  const t = useT();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cap = plan.captions;
  const line = cap.lines.find((l) => t >= l.from && t < l.to);
  if (!line) return null;
  const local = frame - S(line.from);
  const words = line.text.split(" ");
  const bottom = cap.bottom ?? 380;
  const colors = cap.colors ?? ["#ffffff", "#ffe14d", "#7cf4ff", "#ff7ad9"];
  if (cap.style === "sad") {
    const fade = interpolate(local, [0, 20], [0, 1], { extrapolateRight: "clamp" }) * interpolate(frame, [S(line.to) - 8, S(line.to)], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return (
      <div style={{ position: "absolute", left: 80, right: 80, bottom, textAlign: "center", fontFamily: FONT.sad, fontStyle: "italic", fontWeight: 600, fontSize: 52, lineHeight: 1.2, color: "rgba(235,238,245,0.92)", opacity: fade, textShadow: "0 2px 14px rgba(0,0,0,0.9)", filter: `blur(${(1 - fade) * 4}px)`, zIndex: 20 }}>
        {line.text.toLowerCase()}
      </div>
    );
  }
  if (cap.style === "term") {
    const chars = Math.min(line.text.length, Math.floor(local * 1.8) + 1);
    const glitch = Math.floor(frame / 4) % 9 === 0 ? 3 : 0;
    return (
      <div style={{ position: "absolute", left: 40, right: 40, bottom, zIndex: 20, fontFamily: MONO, fontSize: 40, lineHeight: 1.25, color: "#fff", background: "rgba(0,0,0,0.78)", padding: "14px 20px", borderLeft: "8px solid #ff3b30", transform: `translateX(${glitch}px)`, textShadow: glitch ? "-3px 0 #ff3b30, 3px 0 #29c7ff" : undefined }}>
        {line.text.slice(0, chars)}
        <span style={{ opacity: Math.floor(frame / 8) % 2 }}>▌</span>
      </div>
    );
  }
  // pop / kid: по словам, цветные, пружина
  const size = cap.style === "kid" ? 84 : 76;
  return (
    <div style={{ position: "absolute", left: 50, right: 50, bottom, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "4px 18px", zIndex: 20, fontFamily: FONT.pop, fontSize: size, lineHeight: 1.05, textTransform: "uppercase" }}>
      {words.map((w, i) => {
        const p = spring({ frame: local - i * 3, fps, config: { damping: 9, stiffness: 240 }, durationInFrames: 12 });
        const hi = line.hi ? line.hi.indexOf(i) >= 0 : false;
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              color: hi ? colors[(i + 1) % colors.length] : colors[0],
              WebkitTextStroke: `${cap.style === "kid" ? 10 : 9}px #000`,
              paintOrder: "stroke fill",
              transform: `scale(${0.4 + 0.6 * p}) rotate(${(1 - p) * (i % 2 ? 8 : -8) + (hi ? Math.sin(frame * 0.6 + i) * 3 : 0)}deg)`,
              opacity: Math.min(1, p * 2),
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

export const FreeReel: React.FC<{ readonly plan: FreePlan }> = ({ plan }) => {
  const frame = useCurrentFrame();
  const t = frame / FREE_FPS;
  const vig = plan.vignette?.find((v) => t >= v.from && t < v.to);
  const lb = plan.letterbox?.some((v) => t >= v.from && t < v.to);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Base plan={plan} />
      {plan.items.map((it, i) => (
        <Sequence key={i} from={S(it.from)} durationInFrames={Math.max(1, S(it.to) - S(it.from))} layout="none">
          <Item item={it} />
        </Sequence>
      ))}
      {vig ? <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 35%, rgba(0,0,0,${vig.strength}) 100%)`, zIndex: 12 }} /> : null}
      {lb ? (
        <>
          <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 230, background: "#000", zIndex: 13 }} />
          <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 230, background: "#000", zIndex: 13 }} />
        </>
      ) : null}
      {plan.hud === "rec" ? (
        <div style={{ position: "absolute", left: 50, top: 250, zIndex: 14, fontFamily: MONO, fontSize: 36, color: "#fff", textShadow: "0 0 6px #000" }}>
          <span style={{ color: "#ff3b30", opacity: Math.floor(frame / 15) % 2 ? 1 : 0.25 }}>● REC</span>
          <div style={{ fontSize: 28, marginTop: 6 }}>CAM-01 · 03:17:{(Math.floor(t) % 60 < 10 ? "0" : "") + String(Math.floor(t) % 60)}</div>
        </div>
      ) : null}
      {(plan.flashes ?? []).map((f, i) => {
        const d = f.dur ?? 0.25;
        const k = t < f.at ? 0 : interpolate(t, [f.at, f.at + d], [0.85, 0], { extrapolateRight: "clamp" });
        return k > 0 ? <AbsoluteFill key={i} style={{ background: f.color, opacity: k, zIndex: 15 }} /> : null;
      })}
      <Captions plan={plan} />
      {(plan.sfx ?? []).map((s, i) => (
        <Sequence key={`s${i}`} from={S(s.at)} durationInFrames={S(s.maxSec ?? 3)} layout="none">
          <Audio src={staticFile(s.src)} volume={s.volume ?? 0.6} />
        </Sequence>
      ))}
      {plan.music ? (
        <Audio
          src={staticFile(plan.music.src)}
          startFrom={S(plan.music.startAt ?? 0)}
          volume={(f) => plan.music!.volume * Math.min(1, f / 30) * Math.min(1, Math.max(0, (S(plan.end) - f) / 45))}
        />
      ) : null}
    </AbsoluteFill>
  );
};
