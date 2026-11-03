import React, { useEffect, useState } from "react";
import {
  AbsoluteFill,
  Audio,
  cancelRender,
  Easing,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
} from "remotion";
import { REEL_FONT, waitReelFont } from "../reel80/font";
import { SFX, Sfx } from "../reel80/sound";
import { Bubble, Placement, POSES, Shot, Sign } from "./data";

export type DialogLine = { readonly who: string; readonly text: string; readonly start: number; readonly end: number };
export type Dialog = {
  readonly fps: number;
  readonly frames: number;
  readonly lines: readonly DialogLine[];
  readonly env: Record<string, readonly number[]>;
};

const MOUTH_OPEN_AT = 0.16; // порог огибающей, выше которого рот открыт
const SUB_TOP = 930;
const MUSIC_VOLUME = 0.055;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const levelAt = (dialog: Dialog, who: string, absFrame: number, fps: number): number =>
  dialog.env[who]?.[Math.round(absFrame * (dialog.fps / fps))] ?? 0;

const Shadow: React.FC<{ readonly x: number; readonly floor: number; readonly width: number }> = ({ x, floor, width }) => (
  <div
    style={{
      position: "absolute",
      left: x - width * 0.46,
      top: floor - width * 0.05,
      width: width * 0.92,
      height: width * 0.1,
      borderRadius: "50%",
      background: "radial-gradient(ellipse at center, rgba(0,0,0,0.38), rgba(0,0,0,0) 70%)",
    }}
  />
);

const Actor: React.FC<{ readonly p: Placement; readonly dialog: Dialog; readonly offset: number; readonly phase: number }> = ({
  p,
  dialog,
  offset,
  phase,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const pose = POSES[p.char][p.pose];
  const level = levelAt(dialog, p.char, frame + offset, fps);
  const speaking = Boolean(pose.open && level > MOUTH_OPEN_AT);
  const blinkPeriod = 96 + ((phase * 7) % 40);
  const blinking = Boolean(pose.blink) && !speaking && (frame + phase) % blinkPeriod < 4;
  const file = speaking ? pose.open : blinking ? pose.blink : pose.closed;
  const x =
    p.x1 === undefined
      ? p.x
      : interpolate(frame, [0, durationInFrames * 0.85], [p.x, p.x1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const moving = p.x1 !== undefined && frame < durationInFrames * 0.85;
  const driving = Boolean(p.drive && moving);
  const bob = Math.sin((frame + phase) / (driving ? 3 : 7)) * (driving ? 8 : 4);
  const tilt = driving ? Math.sin((frame + phase) / 4) * 1.2 : 0;
  const breathe = p.breathe ? 1 + 0.07 * Math.sin((frame / fps) * Math.PI) : 1;
  const squash = (1 + 0.03 * Math.min(1, level * 1.5)) * breathe;
  const shakeX = p.shake ? Math.sin(frame * 2.3) * p.shake : 0;
  const shakeY = p.shake ? Math.cos(frame * 3.1) * p.shake * 0.5 : 0;

  return (
    <>
      <Shadow x={x} floor={p.floor} width={p.width} />
      <Img
        src={staticFile(`lyova/chars/${p.char}/${file}.png`)}
        style={{
          position: "absolute",
          left: x - p.width / 2 + shakeX,
          bottom: 1080 - p.floor - bob + shakeY,
          width: p.width,
          transformOrigin: "50% 100%",
          transform: `rotate(${tilt}deg) scaleX(${(p.flip ? -1 : 1) * breathe}) scaleY(${squash})`,
          filter: "drop-shadow(0 12px 18px rgba(0,0,0,0.25))",
        }}
      />
    </>
  );
};

// Гремлин в пузыре: круглое «окошко» внутри Макса + три кружка-хвостика к Максу.
const BubbleView: React.FC<{ readonly b: Bubble; readonly dialog: Dialog; readonly offset: number }> = ({ b, dialog, offset }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 11, stiffness: 160 } });
  const pose = POSES.gremlin[b.pose];
  const level = levelAt(dialog, "gremlin", frame + offset, fps);
  const file = pose.open && level > MOUTH_OPEN_AT ? pose.open : pose.closed;
  const sx = b.shake ? Math.sin(frame * 2.7) * b.shake : 0;
  const sy = b.shake ? Math.cos(frame * 3.3) * b.shake * 0.6 : 0;
  const tail = b.tail;
  const dots = tail
    ? [0.82, 0.64, 0.46].map((t, i) => ({
        x: b.x + (tail.x - b.x) * t,
        y: b.y + (tail.y - b.y) * t,
        r: 16 + i * 9,
      }))
    : [];

  return (
    <>
      {dots.map((d, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: d.x - d.r,
            top: d.y - d.r,
            width: d.r * 2,
            height: d.r * 2,
            borderRadius: "50%",
            background: "#fff",
            border: "4px solid #d9c8ff",
            transform: `scale(${pop})`,
          }}
        />
      ))}
      <div
        style={{
          position: "absolute",
          left: b.x - b.size / 2 + sx,
          top: b.y - b.size / 2 + sy,
          width: b.size,
          height: b.size,
          borderRadius: "50%",
          overflow: "hidden",
          border: "10px solid #fff",
          boxShadow: "0 24px 60px rgba(60,20,100,0.4)",
          background: "radial-gradient(circle at 50% 35%, #ffeaf7, #b9a3ff)",
          transform: `scale(${pop})`,
        }}
      >
        <Img
          src={staticFile(`lyova/chars/gremlin/${file}.png`)}
          style={{
            position: "absolute",
            left: "5%",
            bottom: "6%",
            width: "90%",
            transform: `scale(${1 + 0.04 * Math.min(1, level * 2)})`,
            transformOrigin: "50% 100%",
          }}
        />
      </div>
    </>
  );
};

// Знак «СТОП» стоит у дороги: часть мира, а не плашка поверх сцены.
const SignView: React.FC<{ readonly s: Sign }> = ({ s }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 9, stiffness: 180 } });
  const w = s.width;
  return (
    <div
      style={{
        position: "absolute",
        left: s.x - w / 2,
        top: s.floor - w * 1.9,
        width: w,
        height: w * 1.9,
        transform: `scale(${pop})`,
        transformOrigin: "50% 100%",
      }}
    >
      <div
        style={{
          position: "absolute",
          left: "44%",
          top: w,
          width: "12%",
          height: w * 0.9,
          background: "linear-gradient(90deg,#9aa3b2,#d8dde6,#9aa3b2)",
          borderRadius: 8,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: w,
          height: w,
          background: "#e02b2b",
          clipPath: "polygon(30% 0, 70% 0, 100% 30%, 100% 70%, 70% 100%, 30% 100%, 0 70%, 0 30%)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          boxShadow: "inset 0 0 0 10px #fff",
        }}
      >
        <span style={{ fontFamily: "var(--lv-font)", fontWeight: 900, fontSize: w * 0.27, color: "#fff", letterSpacing: "0.02em" }}>СТОП</span>
      </div>
    </div>
  );
};

const ShotView: React.FC<{
  readonly shot: Shot;
  readonly dialog: Dialog;
  readonly seed: number;
  readonly offsetFrames: number;
}> = ({ shot, dialog, seed, offsetFrames }) => {
  const frame = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const z = interpolate(frame, [0, durationInFrames], [shot.cam.z0, shot.cam.z1], {
    easing: Easing.inOut(Easing.quad),
    extrapolateRight: "clamp",
  });
  const progress = interpolate(frame, [0, durationInFrames], [0, 1], { easing: Easing.inOut(Easing.quad), extrapolateRight: "clamp" });
  const tx = (shot.cam.tx0 ?? 0) + ((shot.cam.tx1 ?? 0) - (shot.cam.tx0 ?? 0)) * progress;
  const ty = (shot.cam.ty0 ?? 0) + ((shot.cam.ty1 ?? 0) - (shot.cam.ty0 ?? 0)) * progress;
  const alarmPulse = shot.alarm ? 0.22 * Math.abs(Math.sin(frame / 4.5)) : 0;
  const voiceFrame = seed - offsetFrames; // кадр на дорожке голоса (она начинается после вступления)

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translate(${tx}px, ${ty}px) scale(${z})`, transformOrigin: `${shot.cam.cx}px ${shot.cam.cy}px` }}>
        <Img
          src={staticFile(`lyova/bg/${shot.bg}.jpg`)}
          style={{ width: "100%", height: "100%", objectFit: "cover", filter: shot.blurBg ? "blur(14px) brightness(0.85)" : undefined }}
        />
        {shot.sign ? <SignView s={shot.sign} /> : null}
        {shot.chars.map((p, i) => (
          <Actor key={`${p.char}-${i}`} p={p} dialog={dialog} offset={voiceFrame} phase={seed + i * 5} />
        ))}
        {shot.bubble && !shot.bubble.screen ? <BubbleView b={shot.bubble} dialog={dialog} offset={voiceFrame} /> : null}
      </AbsoluteFill>
      {shot.bubble?.screen ? <BubbleView b={shot.bubble} dialog={dialog} offset={voiceFrame} /> : null}
      {shot.alarm ? (
        <AbsoluteFill
          style={{ background: `radial-gradient(circle at 50% 40%, rgba(255,30,30,${alarmPulse}), rgba(255,30,30,${alarmPulse * 0.4}))` }}
        />
      ) : null}
      <Sfx src={SFX.whoosh} volume={0.1} maxFrames={14} />
      {(shot.sfx ?? []).map((c, i) => {
        const frames = Math.max(1, Math.round((c.dur ?? 1.2) * fps));
        return (
          <Sequence key={i} from={Math.round((c.at ?? 0) * fps)} durationInFrames={frames}>
            <Audio src={staticFile(c.src)} volume={(f) => (c.vol ?? 0.3) * Math.min(1, Math.max(0, (frames - f) / 6))} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};

// Субтитры: нижняя полоса, не больше двух строк, реплика режется на куски до 64 знаков и показывается по частям в такт речи.
const SUB_CHUNK = 64;
const chunkText = (text: string): string[] => {
  const sentences = text.match(/[^.!?…]+[.!?…]*\s*/g) ?? [text];
  const chunks: string[] = [];
  for (const sentence of sentences) {
    let rest = sentence.trim();
    while (rest.length > SUB_CHUNK) {
      const cut = Math.max(rest.lastIndexOf(", ", SUB_CHUNK), rest.lastIndexOf(": ", SUB_CHUNK), rest.lastIndexOf(" ", SUB_CHUNK));
      chunks.push(rest.slice(0, cut > 20 ? cut + 1 : SUB_CHUNK).trim());
      rest = rest.slice(cut > 20 ? cut + 1 : SUB_CHUNK).trim();
    }
    if (rest) {
      chunks.push(rest);
    }
  }
  return chunks;
};

const Subtitle: React.FC<{ readonly line: DialogLine }> = ({ line }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const chunks = chunkText(line.text);
  const total = chunks.reduce((sum, c) => sum + c.length, 0);
  const progress = Math.min(0.999, frame / fps / Math.max(0.1, line.end - line.start));
  let acc = 0;
  let current = chunks[chunks.length - 1];
  for (const c of chunks) {
    acc += c.length / total;
    if (progress < acc) {
      current = c;
      break;
    }
  }
  return (
    <div
      style={{
        position: "absolute",
        left: 160,
        right: 160,
        top: SUB_TOP,
        textAlign: "center",
        fontFamily: "var(--lv-font)",
        fontWeight: 800,
        fontSize: 58,
        lineHeight: 1.1,
        color: "#fff",
        WebkitTextStroke: "3px rgba(20,20,40,0.85)",
        paintOrder: "stroke fill",
        textShadow: "0 6px 16px rgba(0,0,0,0.45)",
      }}
    >
      {current}
    </div>
  );
};

export const LyovaScene: React.FC<{
  readonly shots: readonly Shot[];
  readonly dialog: Dialog;
  readonly audio: string;
  readonly lead: number; // секунды вступления до голоса
  readonly music: string;
}> = ({ shots, dialog, audio, lead, music }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  useEffect(() => {
    waitReelFont()
      .then(() => continueRender(handle))
      .catch(cancelRender);
  }, [continueRender, handle]);
  const leadFrames = Math.round(lead * fps);

  return (
    <AbsoluteFill style={{ backgroundColor: "#111", ["--lv-font" as string]: REEL_FONT } as React.CSSProperties}>
      {shots.map((shot, i) => (
        <Sequence key={i} from={Math.round(shot.from * fps)} durationInFrames={Math.max(1, Math.round((shot.to - shot.from) * fps))}>
          <ShotView shot={shot} dialog={dialog} seed={Math.round(shot.from * fps)} offsetFrames={leadFrames} />
        </Sequence>
      ))}
      {dialog.lines.map((line, i) => (
        <Sequence
          key={i}
          from={Math.round((line.start + lead) * fps)}
          durationInFrames={Math.max(1, Math.round((line.end - line.start) * fps + 8))}
        >
          <Subtitle line={line} />
        </Sequence>
      ))}
      <Sequence from={leadFrames}>
        <Audio src={staticFile(audio)} />
      </Sequence>
      <Audio
        src={staticFile(music)}
        loop
        volume={(f) => MUSIC_VOLUME * Math.min(1, f / 30) * Math.min(1, Math.max(0, (durationInFrames - f) / 60))}
      />
    </AbsoluteFill>
  );
};
