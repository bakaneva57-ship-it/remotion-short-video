import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import dialog from "../data/mult-dialog2.json";
import { REEL_FONT } from "../reel80/font";
import { SFX, Sfx } from "../reel80/sound";

// Тест: два готовых персонажа (картинки) оживляются кодом: дыхание, подпрыгивание в такт голосу, реакции, наезд камеры.
// Мимики рта нет: она нужна от генерации видео (липсинк), см. разговор.
const FPS = 30;

type Who = "hero" | "claude";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const Puppet: React.FC<{
  readonly who: Who;
  readonly src: string;
  readonly width: number;
  readonly left: number;
  readonly enterAt: number;
  readonly flip?: boolean;
}> = ({ who, src, width, left, enterAt, flip }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const talk = dialog.env[who][Math.min(frame, dialog.env[who].length - 1)] ?? 0;
  const active = dialog.lines.find((l) => t >= l.start - 0.05 && t < l.end + 0.15);
  const speaking = active?.who === who;
  const enter = spring({ frame: frame - enterAt, fps, config: { damping: 12, stiffness: 120 } });

  // слушатель реагирует: герой на ответ Клода откидывается, Клод на крик героя наклоняется вперёд
  const listening = active !== undefined && active.who !== who;
  const react = listening ? Math.sin(Math.min(1, (t - active.start) / 0.4) * Math.PI * 0.5) : 0;
  const punch = who === "claude" && t > 8.3 ? interpolate(t, [8.3, 8.45, 8.6], [0, 1, 0], clamp) : 0; // «Сегодня пятница.»
  const sway = Math.sin(frame / 14 + (who === "hero" ? 0 : 2)) * 1.3;
  const breathe = 1 + Math.sin(frame / 10) * 0.008;
  const wobble = Math.sin(frame / 2.6) * talk * 3.2;
  const rotate = sway + wobble + (who === "hero" ? -react * 4 : react * 2.5) + Math.sin(frame * 3) * punch * 2;
  const lift = -talk * 26 - (speaking ? 10 : 0);
  const scale = (speaking ? 1.06 : 0.98) * (1 + talk * 0.05) * breathe + punch * 0.05;

  return (
    <div
      style={{
        position: "absolute", left, bottom: 230, width,
        transformOrigin: "50% 100%",
        transform: `translateY(${(1 - enter) * 700 + lift}px) rotate(${rotate}deg) scale(${scale}) scaleX(${flip ? -1 : 1})`,
        filter: speaking ? "brightness(1.06)" : "brightness(0.82) saturate(0.9)",
      }}
    >
      <Img src={staticFile(src)} style={{ width: "100%", display: "block", clipPath: "inset(0 0 3.5% 0)", filter: "drop-shadow(0 30px 30px rgba(0,0,0,0.45))" }} />
    </div>
  );
};

export const PuppetDialog: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  const line = dialog.lines.find((l) => t >= l.start && t < l.end + 0.1);

  // камера медленно наезжает на говорящего
  const focusX = line?.who === "claude" ? 70 : 30;
  const zoom = 1.03 + interpolate(frame, [0, 330], [0, 0.07], clamp) + (line ? 0.02 : 0);

  return (
    <AbsoluteFill style={{ backgroundColor: "#120d08" }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, transformOrigin: `${focusX}% 70%` }}>
        <Img src={staticFile("mult/bg-temple.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "brightness(0.7) saturate(1.1)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,8,4,0.55) 0%, rgba(10,8,4,0) 35%, rgba(10,8,4,0.55) 100%)" }} />
        <div style={{ position: "absolute", left: 20, bottom: 215, width: 400, height: 70, borderRadius: "50%", background: "rgba(0,0,0,0.45)", filter: "blur(18px)" }} />
        <div style={{ position: "absolute", right: 50, bottom: 205, width: 560, height: 80, borderRadius: "50%", background: "rgba(0,0,0,0.5)", filter: "blur(20px)" }} />
        <Puppet who="claude" src="mult/claude.png" width={620} left={430} enterAt={10} />
        <Puppet who="hero" src="mult/hero.png" width={430} left={10} enterAt={0} />
      </AbsoluteFill>
      <div
        style={{
          position: "absolute", left: 80, right: 80, top: 330, textAlign: "center", color: "#fff", fontFamily: REEL_FONT,
          fontSize: 68, fontWeight: 700, lineHeight: 1.15, textShadow: "0 4px 26px rgba(0,0,0,0.75)",
          opacity: line ? 1 : 0, transform: `scale(${line ? 1 + Math.max(0, 0.18 - (t - line.start)) * 0.5 : 1})`,
        }}
      >
        {line?.text}
      </div>
      {dialog.lines.map((l, i) => (
        <Sfx key={i} src={i === 3 ? SFX.alert : SFX.popWhoosh} volume={i === 3 ? 0.3 : 0.35} atFrame={Math.round(l.start * FPS)} maxFrames={24} />
      ))}
      <Audio src={staticFile("mult/dialog2.wav")} />
    </AbsoluteFill>
  );
};
