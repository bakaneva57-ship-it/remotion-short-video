// UGC-ролик 30.11: говорящая голова + субтитры (Onest) + акцентные фразы курсивом (Playfair), вылетают со звуком.
import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
import { loadFont as loadUnbounded } from "@remotion/google-fonts/Unbounded";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { continueRender, delayRender } from "remotion";
import { UgcMotion, type UgcMotionCue } from "./UgcMotion";

const onest = loadOnest("normal", { weights: ["600"], subsets: ["cyrillic", "latin"] }).fontFamily;
const unbounded = loadUnbounded("normal", { weights: ["700"], subsets: ["cyrillic", "latin"] }).fontFamily;
const montserrat = loadMontserrat("normal", { weights: ["900"], subsets: ["cyrillic", "latin"] }).fontFamily;
const localFont = (name: string, file: string) => {
  if (typeof document === "undefined") return name;
  const h = delayRender("font " + name);
  new FontFace(name, `url('${staticFile(file)}')`).load().then((f) => { document.fonts.add(f); continueRender(h); }).catch(() => continueRender(h));
  return name;
};
const druk = localFont("DrukCyr", "fonts/DrukCyr-Bold.woff2");
const evolventa = localFont("EvolventaU", "fonts/Evolventa-Bold.otf");
const syntachron = localFont("Syntachron", "ugc/paradoks/Syntachron-Bold.ttf");
// Варианты акцента (без плашки). Playfair убран навсегда по её слову 30.11.
const ACCENT_FONTS: Record<string, React.CSSProperties> = {
  A: { fontFamily: unbounded, fontWeight: 700, fontSize: 78, textTransform: "lowercase", letterSpacing: -1 },
  B: { fontFamily: druk, fontSize: 150, textTransform: "uppercase", letterSpacing: 1, lineHeight: 0.92 },
  C: { fontFamily: montserrat, fontWeight: 900, fontSize: 86, textTransform: "uppercase", letterSpacing: -1 },
  D: { fontFamily: evolventa, fontSize: 92, textTransform: "lowercase" },
  Syntachron: { fontFamily: syntachron, fontSize: 124, lineHeight: 1.08, letterSpacing: -2 },
};

export type UgcCap = { s: number; e: number; t: string };
export type UgcAccent = { s: number; e: number; t: string; y?: number; from?: "left" | "right" | "up"; sfx?: string; flat?: boolean; size?: number };
export type UgcInsert = { s: number; e: number; src: string; mode: "full" | "split"; from?: number };
type MontageInsert = { s: number; e: number; stills: string[] };
export type UgcPlan = { video: string; dur: number; caps: UgcCap[]; accents: UgcAccent[]; font?: string; inserts?: UgcInsert[]; montage?: MontageInsert; motion?: UgcMotionCue[] };

export const ugcFrames = (p: UgcPlan) => Math.ceil(p.dur * 30);

const Caption: React.FC<{ t: string; seam?: boolean }> = ({ t, seam }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 3], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: seam ? "flex-start" : "flex-end", alignItems: "center", paddingTop: seam ? 925 : 0, paddingBottom: seam ? 0 : 440, paddingLeft: 110, paddingRight: 110 }}>
      <div style={{ opacity: o, fontFamily: onest, fontWeight: 600, fontSize: 56, lineHeight: 1.18, color: "#fff",
        textAlign: "center", width: "100%", textShadow: "0 2px 14px rgba(0,0,0,.55), 0 0 2px rgba(0,0,0,.6)" }}>{t}</div>
    </AbsoluteFill>
  );
};

const Accent: React.FC<{ a: UgcAccent; len: number; font: string }> = ({ a, len, font }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sp = spring({ frame: f, fps, config: { damping: 13, stiffness: 140, mass: 0.8 } });
  const out = interpolate(f, [len - 6, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const dir = a.from ?? "left";
  const dx = dir === "left" ? -700 : dir === "right" ? 700 : 0;
  const dy = dir === "up" ? 300 : 0;
  const tx = interpolate(sp, [0, 1], [dx, 0]);
  const ty = interpolate(sp, [0, 1], [dy, 0]);
  const rot = a.flat ? 0 : interpolate(sp, [0, 1], [dir === "right" ? 6 : -6, -2]);
  return (
    <AbsoluteFill style={{ alignItems: "center", top: a.y ?? 300 }}>
      <div style={{ transform: `translate(${tx}px, ${ty}px) rotate(${rot}deg) scale(${interpolate(sp, [0, 1], [0.8, 1])})`,
        opacity: Math.min(1, sp * 1.5) * out, ...ACCENT_FONTS[font], fontSize: a.size ?? ACCENT_FONTS[font].fontSize, whiteSpace: "pre-line", color: "#fff", textAlign: "center", maxWidth: 940, lineHeight: (ACCENT_FONTS[font].lineHeight as number) ?? 1.02,
        textShadow: "0 4px 24px rgba(0,0,0,.45), 0 0 3px rgba(0,0,0,.35)"}}>{a.t}</div>
    </AbsoluteFill>
  );
};

const Montage: React.FC<{ insert: MontageInsert }> = ({ insert }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const playhead = interpolate(frame, [0.25 * fps, (insert.e - insert.s - 0.18) * fps], [14, 790], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ background: "#18201d", alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "relative", marginTop: -180, transform: "rotate(-3deg)", width: 810 }}>
        <div style={{ color: "#f4eee4", fontFamily: syntachron, fontSize: 94, lineHeight: 1, marginBottom: 44 }}>Клодик<br />смонтировал</div>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 10, position: "relative" }}>
          {insert.stills.map((src, index) => {
            const reveal = spring({ frame: frame - index * 5, fps, config: { damping: 20 } });
            return (
              <Img key={src} src={staticFile(src)} style={{ width: "100%", height: 360, objectFit: "cover",
                opacity: Math.max(0, Math.min(1, reveal)), translate: `0 ${(1 - reveal) * 45}px` }} />
            );
          })}
          <div style={{ position: "absolute", left: playhead, top: -13, bottom: -13, width: 4,
            background: "#d6ef9e", boxShadow: "0 0 15px #d6ef9e88" }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const UgcReel: React.FC<{ plan: UgcPlan }> = ({ plan }) => {
  const { fps } = useVideoConfig();
  const S = (t: number) => Math.round(t * fps);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile(plan.video)} />
      {(plan.inserts ?? []).map((ins, i) => (
        <Sequence key={"i" + i} from={S(ins.s)} durationInFrames={S(ins.e) - S(ins.s)}>
          {ins.mode === "full" ? (
            <AbsoluteFill><OffthreadVideo src={staticFile(ins.src)} muted startFrom={S(ins.from ?? 0)} style={{ width: "100%", height: "100%", objectFit: "cover" }} /></AbsoluteFill>
          ) : (
            <AbsoluteFill>
              <div style={{ position: "absolute", top: 0, left: 0, width: 1080, height: 960, overflow: "hidden" }}>
                <OffthreadVideo src={staticFile(ins.src)} muted startFrom={S(ins.from ?? 0)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
              </div>
              <div style={{ position: "absolute", top: 960, left: 0, width: 1080, height: 960, overflow: "hidden" }}>
                <OffthreadVideo src={staticFile(plan.video)} muted startFrom={S(ins.s)} style={{ width: 1080, height: 1920, marginTop: -330 }} />
              </div>
            </AbsoluteFill>
          )}
        </Sequence>
      ))}
      {plan.motion?.map((cue) => (
        <Sequence key={cue.s} from={S(cue.s)} durationInFrames={S(cue.e) - S(cue.s)}>
          <UgcMotion cue={cue} font={syntachron} />
          <Audio src={staticFile("assets/sfx/text-whoosh-2.mp3")} volume={0.12} />
        </Sequence>
      ))}
      {plan.montage && (
        <Sequence from={S(plan.montage.s)} durationInFrames={S(plan.montage.e) - S(plan.montage.s)}>
          <Montage insert={plan.montage} />
          <Audio src={staticFile("assets/sfx/text-whoosh-2.mp3")} volume={0.12} />
        </Sequence>
      )}
      <AbsoluteFill style={{ background: "linear-gradient(to top, rgba(0,0,0,.42) 0%, rgba(0,0,0,.18) 22%, rgba(0,0,0,0) 38%)" }} />
      {plan.caps.map((c, i) => (
        <Sequence key={"c" + i} from={S(c.s)} durationInFrames={Math.max(1, S(c.e) - S(c.s))}><Caption t={c.t} seam={(plan.inserts ?? []).some((x) => x.mode === "split" && c.s >= x.s - 0.2 && c.s < x.e)} /></Sequence>
      ))}
      {plan.accents.map((a, i) => {
        const len = Math.max(15, S(a.e) - S(a.s));
        return (
          <Sequence key={"a" + i} from={S(a.s)} durationInFrames={len}>
            <Accent a={a} len={len} font={plan.font ?? "A"} />
            <Audio src={staticFile(a.sfx ?? (i % 2 ? "assets/sfx/text-whoosh-2.mp3" : "assets/sfx/text-whoosh-1.mp3"))} volume={0.12} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
