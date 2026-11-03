import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Onest";

const { fontFamily } = loadFont("normal", { weights: ["600", "800"], subsets: ["cyrillic", "latin"] });

const INK = "#141210";
const CREAM = "#F6EEDF";
const RED = "#E5352B";

export type TalkCardProps = {
  readonly kind: "image" | "video" | "stat" | "chapter" | "text";
  readonly dur: number; // секунды
  readonly title?: string;
  readonly sub?: string;
  readonly value?: string;
  readonly src?: string; // путь внутри public
  readonly n?: number; // номер главы
  readonly side?: "right" | "left";
};

// Появление: пружина 0 → 1; исчезновение: затухание за последние 8 кадров.
const useLife = () => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const inn = spring({ frame, fps, config: { damping: 15, stiffness: 140 } });
  const out = interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return { inn, out, frame };
};

const HANDLES: readonly React.CSSProperties[] = [{ top: -12, left: -12 }, { top: -12, right: -12 }, { bottom: -12, left: -12 }, { bottom: -12, right: -12 }];

// Рамка выделения как в «примерах эффектов»: тонкая линия и квадратики по углам.
const Selection: React.FC = () => (
  <div style={{ position: "absolute", inset: -16, border: `3px solid ${RED}`, pointerEvents: "none" }}>
    {HANDLES.map((s, i) => (
      <div key={i} style={{ position: "absolute", width: 22, height: 22, background: "#fff", border: `3px solid ${RED}`, ...s }} />
    ))}
  </div>
);

const Shell: React.FC<{ readonly side: "right" | "left"; readonly children: React.ReactNode; readonly width?: number }> = ({ side, children, width = 800 }) => {
  const { inn, out } = useLife();
  const scale = interpolate(inn, [0, 1], [0.9, 1]);
  const ty = interpolate(inn, [0, 1], [26, 0]);
  return (
    <AbsoluteFill style={{ fontFamily }}>
      <div
        style={{
          position: "absolute",
          top: 90,
          [side]: 96,
          width,
          opacity: Math.min(inn, 1) * out,
          transform: `translateY(${ty}px) scale(${scale})`,
          transformOrigin: side === "right" ? "top right" : "top left",
          background: "rgba(251,247,239,0.94)",
          borderRadius: 36,
          padding: 22,
          boxShadow: "0 30px 80px rgba(20,18,16,0.35)",
        }}
      >
        <Selection />
        {children}
      </div>
    </AbsoluteFill>
  );
};

const Caption: React.FC<{ readonly title?: string; readonly sub?: string }> = ({ title, sub }) => (
  <div style={{ padding: "22px 10px 6px" }}>
    {title ? <div style={{ fontSize: 46, fontWeight: 800, lineHeight: 1.08, color: INK, letterSpacing: -1 }}>{title}</div> : null}
    {sub ? <div style={{ fontSize: 30, fontWeight: 600, lineHeight: 1.2, color: "#5a5149", marginTop: 8 }}>{sub}</div> : null}
  </div>
);

export const TalkCard: React.FC<TalkCardProps> = (p) => {
  const side = p.side ?? "right";
  if (p.kind === "image" && p.src) {
    return (
      <Shell side={side}>
        <Img src={staticFile(p.src)} style={{ width: 756, height: 540, objectFit: "cover", objectPosition: "top", borderRadius: 22, display: "block" }} />
        <Caption title={p.title} sub={p.sub} />
      </Shell>
    );
  }
  if (p.kind === "video" && p.src) {
    return (
      <Shell side={side}>
        <div style={{ width: 756, height: 540, borderRadius: 22, overflow: "hidden", background: INK, display: "flex", justifyContent: "center" }}>
          <OffthreadVideo src={staticFile(p.src)} muted style={{ height: 540, width: "auto" }} />
        </div>
        <Caption title={p.title} sub={p.sub} />
      </Shell>
    );
  }
  if (p.kind === "stat") {
    return (
      <Shell side={side} width={760}>
        <div style={{ padding: "18px 14px 6px" }}>
          <div style={{ fontSize: 150, fontWeight: 800, lineHeight: 1, letterSpacing: -6, color: RED }}>{p.value}</div>
          <Caption title={p.title} sub={p.sub} />
        </div>
      </Shell>
    );
  }
  if (p.kind === "text") {
    return (
      <Shell side={side} width={760}>
        <div style={{ padding: "14px 10px" }}>
          <div style={{ fontSize: 66, fontWeight: 800, lineHeight: 1.05, letterSpacing: -2, color: INK }}>{p.title}</div>
          {p.sub ? <div style={{ fontSize: 32, fontWeight: 600, color: "#5a5149", marginTop: 14 }}>{p.sub}</div> : null}
        </div>
      </Shell>
    );
  }
  return <Chapter {...p} />;
};

// Глава: плашка слева сверху, выезжает слева.
const Chapter: React.FC<TalkCardProps> = ({ n, title }) => {
  const { inn, out } = useLife();
  const tx = interpolate(inn, [0, 1], [-60, 0]);
  return (
    <AbsoluteFill style={{ fontFamily }}>
      <div style={{ position: "absolute", top: 70, left: 70, opacity: Math.min(inn, 1) * out, transform: `translateX(${tx}px)`, display: "flex", alignItems: "center", gap: 22, background: INK, borderRadius: 24, padding: "20px 34px 22px 26px" }}>
        <div style={{ background: RED, color: CREAM, fontSize: 30, fontWeight: 800, borderRadius: 14, padding: "6px 16px", letterSpacing: 1 }}>ГЛАВА {n}</div>
        <div style={{ color: CREAM, fontSize: 46, fontWeight: 800, letterSpacing: -1 }}>{title}</div>
      </div>
    </AbsoluteFill>
  );
};
