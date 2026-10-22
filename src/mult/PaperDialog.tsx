import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import dialog from "../data/mult-dialog3.json";
import { REEL_FONT } from "../reel80/font";
import { SFX, Sfx } from "../reel80/sound";

// «Бумажный» мульт-диалог: детали (позы, головы с разным ртом) сгенерированы в Magnific, анимация и монтаж кодом.
// Крупные планы: рот переключается по громкости голоса (закрыт / «о» / «а»), моргание, лёгкое покачивание.
const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Who = "hero" | "claude";
type Pose = string;
type Shot =
  | { readonly kind: "wide"; readonly from: number; readonly to: number; readonly hero: Pose; readonly claude: Pose; readonly zoom?: number }
  | { readonly kind: "head"; readonly from: number; readonly to: number; readonly who: Who; readonly emotion: string };

const SHOTS: readonly Shot[] = [
  { kind: "wide", from: 0, to: 2.3, hero: "panic", claude: "cross" },
  { kind: "head", from: 2.3, to: 4.0, who: "claude", emotion: "smirk" },
  { kind: "head", from: 4.0, to: 5.0, who: "hero", emotion: "sad" },
  { kind: "head", from: 5.0, to: 6.3, who: "claude", emotion: "grin" },
  { kind: "wide", from: 6.3, to: 8.0, hero: "shrug", claude: "thumbs", zoom: 1.08 },
  { kind: "head", from: 8.0, to: 9.7, who: "hero", emotion: "shock" },
  { kind: "head", from: 9.7, to: 10.9, who: "claude", emotion: "smirk" },
  { kind: "wide", from: 10.9, to: 13.2, hero: "panic", claude: "facepalm", zoom: 1.06 },
];
const shotAt = (t: number): Shot => SHOTS.find((s) => t >= s.from && t < s.to) ?? SHOTS[SHOTS.length - 1];

const KEY: Record<string, string> = { память: "#ff5a4d", закончилась: "#ff5a4d", удалил: "#ffd23f", четырнадцать: "#ffd23f", гигов: "#ffd23f", корзине: "#ff5a4d", "корзине?!": "#ff5a4d" };
const Caption: React.FC<{ readonly t: number }> = ({ t }) => {
  const line = dialog.lines.find((l) => t >= l.start && t < l.end + 0.2);
  if (!line) {
    return null;
  }
  const words = line.text.split(" ");
  const total = words.reduce((n, w) => n + w.length + 2, 0);
  let acc = 0;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 1400, textAlign: "center", fontFamily: REEL_FONT, fontWeight: 800, fontSize: 74, textTransform: "uppercase", lineHeight: 1.1 }}>
      {words.map((w, i) => {
        const at = line.start + ((line.end - line.start) * acc) / total;
        acc += w.length + 2;
        const key = KEY[w.toLowerCase().replace(/[.,!]/g, "")];
        const pop = interpolate(t - at, [0, 0.12], [1.25, 1], clamp);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: 14, opacity: t >= at ? 1 : 0, color: key ?? "#fff", transform: `scale(${pop})`, textShadow: "0 5px 0 rgba(0,0,0,0.6), 0 0 30px rgba(0,0,0,0.7)", WebkitTextStroke: "2px rgba(0,0,0,0.55)" }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

const paper = (name: string): string => staticFile(`mult/paper/${name}.png`);

const mouthFor = (talk: number, emotion: string): string => {
  if (talk > 0.32) return "ah";
  if (talk > 0.1) return "oh";
  return emotion;
};

const Head: React.FC<{ readonly who: Who; readonly emotion: string; readonly frame: number; readonly since: number }> = ({ who, emotion, frame, since }) => {
  const t = frame / FPS;
  const talk = dialog.env[who][Math.min(frame, dialog.env[who].length - 1)] ?? 0;
  const blinkPhase = (frame + (who === "hero" ? 0 : 40)) % 90;
  const expr = blinkPhase > 86 ? "blink" : mouthFor(talk, emotion);
  const pop = interpolate(since, [0, 4], [0.88, 1], clamp);
  const bob = Math.sin(t * 6) * 8 + talk * -16;
  const rot = Math.sin(t * 2.2 + (who === "hero" ? 0 : 1.7)) * 2.2 + talk * 2;
  return (
    <div style={{ position: "absolute", left: 90, right: 90, top: 470 + bob, transform: `rotate(${rot}deg) scale(${pop})`, transformOrigin: "50% 80%" }}>
      <Img src={paper(`${who}-head-${expr}`)} style={{ width: "100%", display: "block", filter: "drop-shadow(0 34px 30px rgba(0,0,0,0.5))" }} />
    </div>
  );
};

const Body: React.FC<{ readonly who: Who; readonly pose: Pose; readonly left: number; readonly width: number; readonly frame: number; readonly speaking: boolean; readonly enter: number }> = ({ who, pose, left, width, frame, speaking, enter }) => {
  const talk = dialog.env[who][Math.min(frame, dialog.env[who].length - 1)] ?? 0;
  const sway = Math.sin(frame / 12 + (who === "hero" ? 0 : 2)) * 1.4 + talk * 2.5;
  const lift = -talk * 22 - (speaking ? 8 : 0);
  return (
    <div style={{ position: "absolute", left, bottom: 540, height: width, transformOrigin: "50% 100%", transform: `translateY(${(1 - enter) * 600 + lift}px) rotate(${sway}deg) scale(${speaking ? 1.04 : 0.98})`, filter: speaking ? "none" : "brightness(0.85)" }}>
      <Img src={paper(`${who}-pose-${pose}`)} style={{ height: "100%", width: "auto", display: "block", filter: "drop-shadow(0 26px 24px rgba(0,0,0,0.5))" }} />
    </div>
  );
};

const Sticker: React.FC<{ readonly t: number }> = ({ t }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const at = 6.4;
  const s = spring({ frame: frame - at * FPS, fps, config: { damping: 9, stiffness: 160 } });
  if (t < at || t > 8.0) return null;
  const out = interpolate(t, [7.8, 8.0], [1, 0], clamp);
  return (
    <div style={{ position: "absolute", left: 540, top: 430, transform: `translate(-50%,-50%) rotate(-6deg) scale(${s * out})`, fontFamily: REEL_FONT, fontWeight: 900, fontSize: 190, color: "#fff", background: "#e8402e", padding: "10px 50px", borderRadius: 18, boxShadow: "0 18px 0 #7a1f14, 0 40px 50px rgba(0,0,0,0.5)", border: "6px solid #fff" }}>
      14 ГБ
    </div>
  );
};

export const PaperDialog: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const shot = shotAt(t);
  const since = (t - shot.from) * FPS;
  const active = dialog.lines.find((l) => t >= l.start - 0.05 && t < l.end + 0.1);
  const flash = interpolate(since, [0, 2], [0.3, 0], clamp);
  const isHead = shot.kind === "head";
  const wideZoom = shot.kind === "wide" ? (shot.zoom ?? 1) : 1;
  const bgScale = (isHead ? 1.55 : 1.04) + interpolate(since, [0, 60], [0, 0.06], clamp);
  const heroEnter = spring({ frame, fps, config: { damping: 12, stiffness: 110 } });
  const claudeEnter = spring({ frame: frame - 6, fps, config: { damping: 12, stiffness: 110 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "#120d08", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${bgScale})`, transformOrigin: isHead ? (shot.who === "hero" ? "30% 45%" : "68% 45%") : "50% 60%", filter: isHead ? "blur(7px) brightness(0.55)" : "brightness(0.9)" }}>
        <Img src={staticFile("mult/paper/roomA.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {shot.kind === "wide" ? (
        <AbsoluteFill style={{ transform: `scale(${wideZoom})`, transformOrigin: "50% 75%" }}>
          <Body who="hero" pose={shot.hero} left={50} width={720} frame={frame} speaking={active?.who === "hero"} enter={heroEnter} />
          <Body who="claude" pose={shot.claude} left={500} width={760} frame={frame} speaking={active?.who === "claude"} enter={claudeEnter} />
        </AbsoluteFill>
      ) : (
        <Head who={shot.who} emotion={shot.emotion} frame={frame} since={since} />
      )}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Sticker t={t} />
      <Caption t={t} />
      {dialog.lines.map((l, i) => (
        <Sfx key={i} src={i === 4 ? SFX.alert : SFX.popWhoosh} volume={0.3} atFrame={Math.round(l.start * FPS)} maxFrames={20} />
      ))}
      <Audio src={staticFile("mult/dialog3.wav")} />
    </AbsoluteFill>
  );
};
