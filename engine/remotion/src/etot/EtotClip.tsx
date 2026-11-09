// Нарезка в стиле «ЭТОТ» (knowledge/styles/etot-panfil.md): база (слайд сверху, спикер снизу), вставки на весь экран,
// субтитры в две строки: мелкая сверху, крупная узкая тёмно-красная под ней. План: src/etot/plan04.json.
import React from "react";
import { loadFont as sofia } from "@remotion/google-fonts/SofiaSansExtraCondensed";
import { loadFont as montserrat } from "@remotion/google-fonts/Montserrat";
import { AbsoluteFill, Easing, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";

const RED = "#8B1A1F";
const FPS = 30;
type Cap = { from: number; to: number; small: string; big: string; key?: boolean };
type Ins = { from: number; to: number; src: string; trimIn?: number };
export type EtotPlan = { video: string; duration: number; captions: Cap[]; inserts: Ins[]; capY: number; smallSize?: number; bigScale?: number };
export const etotFrames = (p: EtotPlan) => Math.round(p.duration * FPS);

const Insert: React.FC<{ src: string; d: number; trimIn: number }> = ({ src, d, trimIn }) => {
  const f = useCurrentFrame();  // кадр внутри вставки (внутри Sequence), поэтому отдельный компонент
  return (
    <AbsoluteFill style={{ opacity: interpolate(f, [0, 5, d - 5, d], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
      <OffthreadVideo src={staticFile(src)} muted startFrom={Math.round(trimIn * FPS)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

export const EtotClip: React.FC<{ plan: EtotPlan }> = ({ plan }) => {
  const [big] = React.useState(() => sofia("normal", { weights: ["800"], subsets: ["latin", "cyrillic"] }).fontFamily);
  const [small] = React.useState(() => montserrat("normal", { weights: ["500", "600"], subsets: ["latin", "cyrillic"] }).fontFamily);
  const t = useCurrentFrame() / FPS;
  const cap = plan.captions.find((c) => t >= c.from && t < c.to);
  const pop = cap ? interpolate(t, [cap.from, cap.from + 0.14], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 0;
  const onIns = plan.inserts.some((i) => t >= i.from && t < i.to);
  const sm = plan.smallSize ?? 40;
  const size = cap ? Math.min(150, 1000 / Math.max(6, cap.big.length * 0.42)) * (plan.bigScale ?? 1) : 0;
  return (
    <AbsoluteFill style={{ background: "black" }}>
      <OffthreadVideo src={staticFile(plan.video)} />
      {plan.inserts.map((i) => (
        <Sequence key={i.src} from={Math.round(i.from * FPS)} durationInFrames={Math.round((i.to - i.from) * FPS)}>
          <Insert src={i.src} d={Math.round((i.to - i.from) * FPS)} trimIn={i.trimIn ?? 0} />
        </Sequence>
      ))}
      {cap && (
        <div style={{ position: "absolute", left: 40, right: 40, top: `${(onIns ? 0.065 : plan.capY) * 100}%`, textAlign: "center", opacity: pop, transform: `translateY(${(1 - pop) * 14}px)` }}>
          {cap.key === false ? (
            <div style={{ fontFamily: small, fontWeight: 500, fontSize: sm * 1.1, lineHeight: 1.15, color: onIns ? "#F3EBDD" : "#151515", textShadow: onIns ? "0 0 10px rgba(0,0,0,0.8)" : "0 0 10px rgba(243,235,221,0.95)" }}>{cap.big}</div>
          ) : (
            <>
              {cap.small && <div style={{ fontFamily: small, fontWeight: 500, fontSize: sm, color: onIns ? "#F3EBDD" : "#151515", textShadow: onIns ? "0 0 10px rgba(0,0,0,0.8)" : "0 0 10px rgba(243,235,221,0.95)", marginBottom: 4 }}>{cap.small}</div>}
              <div style={{ fontFamily: big, fontWeight: 800, fontSize: size, lineHeight: 1, color: RED, whiteSpace: "nowrap", WebkitTextStroke: "7px #F3EBDD", paintOrder: "stroke fill", textShadow: "0 0 14px rgba(243,235,221,0.95)" }}>{cap.big}</div>
            </>
          )}
        </div>
      )}
    </AbsoluteFill>
  );
};
