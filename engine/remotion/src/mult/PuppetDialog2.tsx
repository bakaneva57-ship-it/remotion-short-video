import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import dialog from "../data/mult-dialog2.json";
import { REEL_FONT } from "../reel80/font";
import { SFX, Sfx } from "../reel80/sound";
import { Puppet } from "./PuppetDialog";

// Версия 2: механика из референса «супер»: смена плана каждые 1,5-2 с (крупный/средний/общий), реквизит под смысл фразы,
// субтитры по словам снизу с цветным ключевым словом, жёсткие склейки с «наездом».
const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

type Shot = { readonly from: number; readonly to: number; readonly x: number; readonly y: number; readonly zoom: number };
// камера: точка (в % кадра), на которую наезжаем, и масштаб
const SHOTS: readonly Shot[] = [
  { from: 0, to: 2.0, x: 24, y: 58, zoom: 1.9 }, // герой крупно
  { from: 2.0, to: 3.6, x: 72, y: 62, zoom: 1.55 }, // Клод средним
  { from: 3.6, to: 5.1, x: 74, y: 53, zoom: 2.25 }, // Клод крупно
  { from: 5.1, to: 6.4, x: 24, y: 58, zoom: 1.8 }, // герой крупно
  { from: 6.4, to: 8.2, x: 50, y: 66, zoom: 1.05 }, // общий
  { from: 8.2, to: 9.7, x: 74, y: 53, zoom: 2.4 }, // Клод крупно (панч)
  { from: 9.7, to: 11, x: 45, y: 64, zoom: 1.2 }, // общий, реакция
];

const shotAt = (t: number): Shot => SHOTS.find((s) => t >= s.from && t < s.to) ?? SHOTS[SHOTS.length - 1];

// Слова строки с цветом ключевого слова (как в референсе: белый + жёлтый/красный акцент)
const KEY: Record<string, string> = { удалил: "#ff4d4d", базу: "#ff4d4d", бэкап: "#ffd23f", копию: "#ffd23f", вторник: "#ffd23f", пятница: "#ff4d4d" };

const Caption: React.FC<{ readonly t: number }> = ({ t }) => {
  const line = dialog.lines.find((l) => t >= l.start && t < l.end + 0.2);
  if (!line) {
    return null;
  }
  const words = line.text.split(" ");
  const total = words.reduce((n, w) => n + w.length + 2, 0);
  let acc = 0;
  return (
    <div style={{ position: "absolute", left: 70, right: 70, top: 1380, textAlign: "center", fontFamily: REEL_FONT, fontWeight: 800, fontSize: 78, textTransform: "uppercase", lineHeight: 1.1 }}>
      {words.map((w, i) => {
        const at = line.start + ((line.end - line.start) * acc) / total;
        acc += w.length + 2;
        const key = KEY[w.toLowerCase().replace(/[.,!?]/g, "")];
        const shown = t >= at;
        const pop = interpolate(t - at, [0, 0.12], [1.25, 1], clamp);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: 16, opacity: shown ? 1 : 0, color: key ?? "#fff", transform: `scale(${pop})`, textShadow: "0 5px 0 rgba(0,0,0,0.55), 0 0 30px rgba(0,0,0,0.6)", WebkitTextStroke: "2px rgba(0,0,0,0.5)" }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

const Card: React.FC<{ readonly at: number; readonly until: number; readonly children: React.ReactNode; readonly x?: number; readonly y?: number; readonly rot?: number }> = ({ at, until, children, x = 540, y = 620, rot = -4 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inS = spring({ frame: frame - at * FPS, fps, config: { damping: 11, stiffness: 170 } });
  const out = interpolate(frame, [until * FPS - 6, until * FPS], [1, 0], clamp);
  if (frame < at * FPS || frame > until * FPS) {
    return null;
  }
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `translate(-50%, -50%) scale(${inS * out * 0.8}) rotate(${rot}deg)` }}>{children}</div>
  );
};

const ErrorWindow: React.FC = () => (
  <div style={{ width: 640, borderRadius: 26, overflow: "hidden", background: "#fff", boxShadow: "0 30px 60px rgba(0,0,0,0.5)", fontFamily: REEL_FONT }}>
    <div style={{ background: "#e03b3b", color: "#fff", padding: "14px 24px", fontWeight: 800, fontSize: 36 }}>● ERROR</div>
    <div style={{ padding: "34px 30px", fontSize: 54, fontWeight: 800, color: "#1b1b1b", textAlign: "center" }}>БАЗА УДАЛЕНА<br /><span style={{ fontSize: 120 }}>🗑️</span></div>
  </div>
);

const Folder: React.FC = () => (
  <div style={{ fontFamily: REEL_FONT, textAlign: "center" }}>
    <div style={{ position: "relative", width: 420, height: 300 }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 180, height: 50, borderRadius: "22px 22px 0 0", background: "#f2b134" }} />
      <div style={{ position: "absolute", left: 0, top: 36, width: 420, height: 264, borderRadius: 28, background: "linear-gradient(180deg,#ffd25a,#f2a91d)", boxShadow: "0 30px 60px rgba(0,0,0,0.45)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 120, fontSize: 70, fontWeight: 800, color: "#5a3500" }}>backup</div>
      <div style={{ position: "absolute", right: -26, top: -30, width: 110, height: 110, borderRadius: "50%", background: "#2ecc71", color: "#fff", fontSize: 80, fontWeight: 800, lineHeight: "110px" }}>✓</div>
    </div>
  </div>
);

// Отрывной календарь: лист переворачивается с «ВТОРНИК» на «ПЯТНИЦА» (как в референсе).
const Calendar: React.FC<{ readonly t: number }> = ({ t }) => {
  const flip = interpolate(t, [8.3, 8.5], [0, 1], clamp);
  const day = flip < 0.5 ? "ВТОРНИК" : "ПЯТНИЦА";
  const num = flip < 0.5 ? "20" : "23";
  const shake = t > 8.45 && t < 8.9 ? Math.sin(t * 120) * 6 : 0;
  return (
    <div style={{ width: 460, borderRadius: 24, overflow: "hidden", background: "#fff", boxShadow: "0 30px 60px rgba(0,0,0,0.5)", fontFamily: REEL_FONT, textAlign: "center", transform: `translateX(${shake}px) rotateX(${flip > 0 && flip < 1 ? Math.sin(flip * Math.PI) * 55 : 0}deg)` }}>
      <div style={{ background: flip < 0.5 ? "#2f80ed" : "#e03b3b", color: "#fff", fontSize: 44, fontWeight: 800, padding: "14px 0" }}>ОКТЯБРЬ</div>
      <div style={{ fontSize: 210, fontWeight: 900, color: "#1b1b1b", lineHeight: 1.05 }}>{num}</div>
      <div style={{ fontSize: 56, fontWeight: 800, color: flip < 0.5 ? "#2f80ed" : "#e03b3b", paddingBottom: 22 }}>{day}</div>
    </div>
  );
};

export const PuppetDialog2: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const shot = shotAt(t);
  const since = (t - shot.from) * FPS;
  const push = interpolate(since, [0, 3], [0.9, 1], clamp) * (1 + interpolate(since, [0, 60], [0, 0.07], clamp));
  const zoom = shot.zoom * push;
  const flash = interpolate(since, [0, 2], [0.35, 0], clamp);

  return (
    <AbsoluteFill style={{ backgroundColor: "#120d08", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${shot.x}% ${shot.y}%` }}>
        <Img src={staticFile("mult/bg-temple.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "brightness(0.7) saturate(1.1)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,8,4,0.45) 0%, rgba(10,8,4,0) 35%, rgba(10,8,4,0.55) 100%)" }} />
        <div style={{ position: "absolute", left: 20, bottom: 215, width: 400, height: 70, borderRadius: "50%", background: "rgba(0,0,0,0.45)", filter: "blur(18px)" }} />
        <div style={{ position: "absolute", right: 50, bottom: 205, width: 560, height: 80, borderRadius: "50%", background: "rgba(0,0,0,0.5)", filter: "blur(20px)" }} />
        <Puppet who="claude" src="mult/claude.png" width={620} left={430} enterAt={0} />
        <Puppet who="hero" src="mult/hero.png" width={430} left={10} enterAt={0} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <Card at={0.7} until={2.0} x={540} y={360} rot={-5}><ErrorWindow /></Card>
      <Card at={3.8} until={5.2} x={540} y={340} rot={4}><Folder /></Card>
      <Card at={6.9} until={9.9} x={540} y={340} rot={-3}><Calendar t={t} /></Card>
      <Caption t={t} />
      {[0.7, 3.8, 6.9, 8.3].map((s, i) => (
        <Sfx key={s} src={i === 3 ? SFX.alert : SFX.popWhoosh} volume={0.32} atFrame={Math.round(s * FPS)} maxFrames={24} />
      ))}
      <Audio src={staticFile("mult/dialog2.wav")} />
    </AbsoluteFill>
  );
};
