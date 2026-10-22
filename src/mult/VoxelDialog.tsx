import React, { useMemo } from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import dialog from "../data/mult-dialog.json";
import { REEL_FONT } from "../reel80/font";

// Тест: воксельный мульт-диалог целиком кодом (без нейронок). Голос пока системный (Милена), рот двигается по громкости.
const FPS = 30;
const SKIN = "#c98b5a";
const RED = "#e0463a";

type Face = { readonly talk: number; readonly blink: boolean };

const drawMan = (c: CanvasRenderingContext2D, f: Face): void => {
  c.fillStyle = SKIN;
  c.fillRect(0, 0, 16, 16);
  c.fillStyle = "#b07548"; // тень у подбородка и нос
  c.fillRect(7, 8, 2, 2);
  c.fillRect(0, 14, 16, 2);
  c.fillStyle = "#2b1a12"; // брови
  c.fillRect(3, 4, 4, 1);
  c.fillRect(9, 4, 4, 1);
  if (f.blink) {
    c.fillRect(3, 7, 4, 1);
    c.fillRect(9, 7, 4, 1);
  } else {
    c.fillStyle = "#fff";
    c.fillRect(3, 6, 4, 3);
    c.fillRect(9, 6, 4, 3);
    c.fillStyle = "#1c2b6b";
    c.fillRect(4, 6, 2, 3);
    c.fillRect(10, 6, 2, 3);
  }
  const open = Math.round(f.talk * 4);
  c.fillStyle = "#4a1717";
  c.fillRect(5, 11, 6, 1 + open);
  if (open > 1) {
    c.fillStyle = "#fff";
    c.fillRect(5, 11, 6, 1);
  }
};

const drawCube = (c: CanvasRenderingContext2D, f: Face): void => {
  c.fillStyle = RED;
  c.fillRect(0, 0, 16, 16);
  c.fillStyle = "#c93a30";
  c.fillRect(0, 13, 16, 3);
  c.fillStyle = "#ff8a80"; // румянец
  c.fillRect(2, 9, 2, 2);
  c.fillRect(12, 9, 2, 2);
  c.fillStyle = "#1a0b0b";
  if (f.blink) {
    c.fillRect(3, 6, 3, 1);
    c.fillRect(10, 6, 3, 1);
  } else {
    c.fillRect(3, 4, 3, 4);
    c.fillRect(10, 4, 3, 4);
    c.fillStyle = "#fff";
    c.fillRect(3, 4, 1, 1);
    c.fillRect(10, 4, 1, 1);
  }
  c.fillStyle = "#1a0b0b";
  const open = Math.round(f.talk * 3);
  if (open === 0) {
    c.fillRect(6, 11, 4, 1);
    c.fillRect(5, 10, 1, 1);
    c.fillRect(10, 10, 1, 1);
  } else {
    c.fillRect(5, 10, 6, 1 + open);
  }
};

const useFaceTexture = (draw: (c: CanvasRenderingContext2D, f: Face) => void, face: Face): THREE.CanvasTexture =>
  useMemo(() => {
    const canvas = document.createElement("canvas");
    canvas.width = 16;
    canvas.height = 16;
    const ctx = canvas.getContext("2d");
    if (ctx) {
      draw(ctx, face);
    }
    const tex = new THREE.CanvasTexture(canvas);
    tex.magFilter = THREE.NearestFilter;
    tex.minFilter = THREE.NearestFilter;
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [face.talk, face.blink]);

const Block: React.FC<{
  readonly size: readonly [number, number, number];
  readonly pos: readonly [number, number, number];
  readonly color: string;
}> = ({ size, pos, color }) => (
  <mesh position={[pos[0], pos[1], pos[2]]}>
    <boxGeometry args={[size[0], size[1], size[2]]} />
    <meshStandardMaterial color={color} flatShading roughness={0.85} />
  </mesh>
);

const Head: React.FC<{ readonly size: number; readonly tex: THREE.Texture; readonly color: string }> = ({ size, tex, color }) => (
  <mesh>
    <boxGeometry args={[size, size, size]} />
    {[0, 1, 2, 3, 4, 5].map((i) =>
      i === 4 ? (
        <meshStandardMaterial key={i} attach={`material-${i}`} map={tex} roughness={0.9} />
      ) : (
        <meshStandardMaterial key={i} attach={`material-${i}`} color={color} flatShading roughness={0.9} />
      ),
    )}
  </mesh>
);

const Man: React.FC<{ readonly frame: number; readonly talk: number }> = ({ frame, talk }) => {
  const blink = frame % 84 > 80;
  const tex = useFaceTexture(drawMan, { talk, blink });
  const bob = Math.sin(frame / 9) * 0.05 + talk * 0.08;
  return (
    <group position={[-3.1, 0, 0]} rotation={[0, 0.35, 0]}>
      <group position={[0, 1.5 + bob, 0]} rotation={[talk * 0.06, Math.sin(frame / 20) * 0.08, Math.sin(frame / 15) * 0.03]}>
        <Head size={1.8} tex={tex} color={SKIN} />
        <Block size={[1.9, 0.5, 1.9]} pos={[0, 1.05, 0]} color="#e0468c" />
        <Block size={[1.9, 0.14, 0.9]} pos={[0, 0.85, 1.2]} color="#c0356f" />
        <Block size={[1.92, 0.28, 0.2]} pos={[0, 1.05, 0.96]} color="#ffd3e6" />
      </group>
      <Block size={[2.6, 2.2, 1.3]} pos={[0, -0.6, 0]} color="#f4eef0" />
      <Block size={[0.7, 2, 0.8]} pos={[-1.65, -0.6, 0]} color="#f4eef0" />
      <Block size={[0.7, 2, 0.8]} pos={[1.65, -0.6, 0]} color="#f4eef0" />
      <Block size={[0.5, 0.4, 0.15]} pos={[0, 0.35, 0.68]} color="#d9a441" />
    </group>
  );
};

const Cube: React.FC<{ readonly frame: number; readonly talk: number }> = ({ frame, talk }) => {
  const blink = (frame + 30) % 96 > 92;
  const tex = useFaceTexture(drawCube, { talk, blink });
  const hop = Math.abs(Math.sin(frame / 6)) * talk * 0.25;
  return (
    <group position={[3.2, -0.3 + hop, 0]} rotation={[0, -0.4, Math.sin(frame / 12) * 0.03]}>
      <group position={[0, 1.2, 0]}>
        <Head size={3.2} tex={tex} color={RED} />
        <Block size={[0.5, 0.35, 0.5]} pos={[1, 1.75, 0.2]} color="#f2cfcf" />
      </group>
      {[-1.1, -0.35, 0.35, 1.1].map((x) => (
        <Block key={x} size={[0.4, 1.3, 0.4]} pos={[x, -0.9, 0.3]} color="#b7342b" />
      ))}
    </group>
  );
};

const lineAt = (t: number) => dialog.lines.find((l) => t >= l.start && t < l.end);

export const VoxelDialog: React.FC = () => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = frame / FPS;

  // Камера: кадр сменяется на говорящего (быстрый наезд на 8 кадров), как смены плана в референсе.
  let prev = { x: -3.1, y: 1.6 };
  let cur = prev;
  let since = 99;
  const target = (who: string) => (who === "man" ? { x: -3.1, y: 1.5 } : { x: 3.2, y: 1.1 });
  let last = dialog.lines[0].who;
  let lastStart = 0;
  let prevWho = last;
  let curWho = last;
  for (const l of dialog.lines) {
    if (t >= l.start - 0.1) {
      if (l.who !== last || lastStart === 0) {
        prev = target(last);
        cur = target(l.who);
        prevWho = last;
        curWho = l.who;
        since = (t - (l.start - 0.1)) * FPS;
        last = l.who;
        lastStart = l.start;
      }
    }
  }
  const k = interpolate(since, [0, 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: (x) => 1 - Math.pow(1 - x, 3) });
  const cam = { x: prev.x + (cur.x - prev.x) * k, y: prev.y + (cur.y - prev.y) * k };
  const punch = 1 + interpolate(since, [0, 4, 14], [0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const scaleFor = (who: string) => (who === "man" ? 0.95 : 0.62);
  const s = (scaleFor(prevWho) + (scaleFor(curWho) - scaleFor(prevWho)) * k) * punch;

  const manTalk = dialog.env.man[Math.min(frame, dialog.env.man.length - 1)] ?? 0;
  const cubeTalk = dialog.env.cube[Math.min(frame, dialog.env.cube.length - 1)] ?? 0;
  const line = lineAt(t);

  const code = useMemo(() => {
    const words = ["git push", "rm -rf", "DROP TABLE", "backup", "approved", "deploy", "commit", "restore", "ERROR", "fixed", "npm run", "claude"];
    return Array.from({ length: 22 }, (_, i) => Array.from({ length: 6 }, (_, j) => words[(i * 5 + j * 3) % words.length]).join("   "));
  }, []);

  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #1b2a6b 0%, #0a1033 55%, #05071a 100%)" }}>
      <div style={{ position: "absolute", inset: 0, overflow: "hidden", opacity: 0.22, fontFamily: "monospace", fontSize: 40, color: "#6f8bff", lineHeight: "64px", whiteSpace: "nowrap", transform: `translateY(${-(frame * 3) % 320}px)` }}>
        {code.map((row, i) => (
          <div key={i} style={{ marginLeft: -((i * 97 + frame * 2) % 400) }}>{row}</div>
        ))}
      </div>
      <ThreeCanvas width={width} height={height} camera={{ position: [0, 0, 9], fov: 42 }}>
        <ambientLight intensity={1.15} />
        <directionalLight position={[4, 6, 8]} intensity={2.2} />
        <directionalLight position={[-6, 2, -4]} intensity={1.1} color="#7f9bff" />
        <group position={[-cam.x * s, (-cam.y - 0.9) * s, 0]} scale={s}>
          <gridHelper args={[40, 40, "#3a4fbf", "#18245f"]} position={[0, -2.35, 0]} />
          <Man frame={frame} talk={manTalk} />
          <Cube frame={frame} talk={cubeTalk} />
        </group>
      </ThreeCanvas>
      <div
        style={{
          position: "absolute", left: 90, right: 90, top: 340, textAlign: "center", color: "#fff", fontFamily: REEL_FONT,
          fontSize: 66, fontWeight: 700, lineHeight: 1.15, textShadow: "0 4px 24px rgba(0,0,0,0.6)",
          opacity: line ? 1 : 0,
        }}
      >
        {line?.text}
      </div>
      <Audio src={staticFile("mult/dialog.wav")} />
    </AbsoluteFill>
  );
};
