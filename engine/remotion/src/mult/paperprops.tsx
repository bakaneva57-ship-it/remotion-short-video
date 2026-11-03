import React from "react";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { REEL_FONT } from "../reel80/font";

// Реквизит в стиле «бумажная аппликация»: предметы сгенерированы в Magnific тем же стилем, что и персонажи,
// надписи сделаны «вырезанными из бумаги» буквами (белая кромка, тень, лёгкий наклон каждой буквы).
const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const img = (n: string): string => staticFile(`mult/paper/prop-${n}.png`);

export const CutText: React.FC<{
  readonly text: string;
  readonly size: number;
  readonly color?: string;
  readonly rot?: number;
  readonly tilt?: number;
}> = ({ text, size, color = "#ffd23f", rot = 0, tilt = 3 }) => (
  <div style={{ display: "inline-block", transform: `rotate(${rot}deg)`, fontFamily: REEL_FONT, fontWeight: 900, fontSize: size, lineHeight: 1.05, whiteSpace: "nowrap" }}>
    {text.split("").map((ch, i) => (
      <span
        key={i}
        style={{
          display: "inline-block",
          whiteSpace: "pre",
          color,
          WebkitTextStroke: `${Math.round(size * 0.16)}px #fff6e6`,
          paintOrder: "stroke fill",
          transform: `rotate(${(((i * 37) % 7) - 3) * (tilt / 3)}deg) translateY(${(((i * 53) % 5) - 2) * (size / 40)}px)`,
          textShadow: `0 ${Math.round(size * 0.06)}px 0 rgba(130,85,40,0.55), 0 ${Math.round(size * 0.2)}px ${Math.round(size * 0.18)}px rgba(0,0,0,0.45)`,
        }}
      >
        {ch}
      </span>
    ))}
  </div>
);

export type Win = { readonly at: number; readonly until: number };

// окно появления: пружина на входе, сжатие на выходе
export const useWin = (at: number, until: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const s = spring({ frame: frame - at * FPS, fps, config: { damping: 9, stiffness: 140 } });
  const out = interpolate(t, [until - 0.2, until], [1, 0], clamp);
  return { visible: t >= at && t <= until, scale: s * out, t: t - at };
};

const Stage: React.FC<{ readonly scale: number; readonly top?: number; readonly rot?: number; readonly children: React.ReactNode }> = ({ scale, top = 345, rot = 0, children }) => (
  <div style={{ position: "absolute", left: 540, top, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${scale})`, display: "flex", flexDirection: "column", alignItems: "center", gap: 6 }}>{children}</div>
);

const Obj: React.FC<{ readonly name: string; readonly w: number; readonly style?: React.CSSProperties }> = ({ name, w, style }) => (
  <Img src={img(name)} style={{ width: w, filter: "drop-shadow(0 18px 18px rgba(0,0,0,0.5))", ...style }} />
);

export const ClockProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  return (
    <Stage scale={w.scale} rot={-3}>
      <Obj name="clock" w={300} style={{ transform: `rotate(${Math.sin(w.t * 18) * 6}deg)` }} />
      <CutText text="5 ЧАСОВ" size={120} color="#ff7a3d" rot={-3} />
    </Stage>
  );
};

export const DriveProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  return (
    <Stage scale={w.scale} rot={2}>
      <Obj name="drive" w={330} style={{ transform: `translateX(${Math.sin(w.t * 30) * 4}px)` }} />
      <CutText text="ПАМЯТЬ ЗАБИТА" size={96} color="#ff5a4d" />
    </Stage>
  );
};

export const ScanProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  const x = Math.sin(w.t * 3.5) * 130;
  return (
    <Stage scale={w.scale} rot={-2}>
      <div style={{ position: "relative", width: 560, height: 360 }}>
        <Obj name="laptop" w={520} style={{ position: "absolute", left: 20, top: 40 }} />
        <Obj name="magnifier" w={190} style={{ position: "absolute", left: 190 + x, top: 0, transform: `rotate(${x / 8}deg)` }} />
      </div>
      <CutText text="СКАНИРУЮ ДИСК" size={90} color="#7fd3ff" />
    </Stage>
  );
};

export const FolderGroups: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  const items = [
    { n: "РЕНДЕРЫ", g: "12 ГБ", hue: 0, c: "#ffd23f" },
    { n: "ДУБЛИ", g: "3 ГБ", hue: 70, c: "#9be37a" },
    { n: "УСТАНОВЩИКИ", g: "6 ГБ", hue: 190, c: "#7fd3ff" },
    { n: "ФОТО 18+", g: "19 ГБ", hue: 330, c: "#ff7a8a" },
  ];
  return (
    <Stage scale={w.scale} top={350}>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "6px 40px", width: 860 }}>
        {items.map((it, i) => {
          const pop = interpolate(w.t, [0.1 + i * 0.12, 0.3 + i * 0.12], [0, 1], clamp);
          return (
            <div key={it.n} style={{ display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${pop}) rotate(${i % 2 ? 3 : -3}deg)` }}>
              <Obj name="folder" w={230} style={{ filter: `hue-rotate(${it.hue}deg) drop-shadow(0 14px 14px rgba(0,0,0,0.5))` }} />
              <CutText text={it.n} size={46} color={it.c} />
              <CutText text={it.g} size={74} color="#fff1d0" />
            </div>
          );
        })}
      </div>
    </Stage>
  );
};

export const PickProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  const rows = [0, 1, 2, 3];
  return (
    <Stage scale={w.scale} rot={2}>
      <div style={{ position: "relative", width: 380, height: 440 }}>
        <Obj name="clipboard" w={380} />
        {rows.map((i) => (
          <div key={i} style={{ position: "absolute", left: 64, top: 118 + i * 62, opacity: w.t > 0.5 + i * 0.28 ? 1 : 0 }}>
            <CutText text="✓" size={64} color={i === 3 ? "#ff5a4d" : "#7ddc6a"} />
          </div>
        ))}
      </div>
      <CutText text="КАКУЮ УДАЛИТЬ?" size={84} color="#ffd23f" />
    </Stage>
  );
};

// Цензурный стикер 18+ поверх стопки снимков (сами снимки не показываем)
export const AdultProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  return (
    <Stage scale={w.scale} rot={3}>
      <div style={{ position: "relative", width: 520, height: 430 }}>
        <Obj name="photos" w={440} style={{ position: "absolute", left: 40, top: 40, filter: "blur(6px) drop-shadow(0 18px 18px rgba(0,0,0,0.5))" }} />
        <Obj name="burst" w={360} style={{ position: "absolute", left: 80, top: 20, transform: `rotate(${w.t * 40}deg)` }} />
        <div style={{ position: "absolute", left: 100, top: 130 }}>
          <CutText text="18+" size={170} color="#ff4d4d" />
        </div>
      </div>
    </Stage>
  );
};

// Папка прячется под замок (без тёмных карточек: только бумажные предметы)
export const SecretProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  const drop = interpolate(w.t, [0.35, 0.65], [-220, 0], clamp);
  const bounce = w.t > 0.65 ? Math.sin((w.t - 0.65) * 22) * 8 * Math.max(0, 1 - (w.t - 0.65) * 2.5) : 0;
  return (
    <Stage scale={w.scale} rot={-2}>
      <div style={{ position: "relative", width: 480, height: 400 }}>
        <Obj name="folder" w={420} style={{ position: "absolute", left: 30, top: 80 }} />
        <Obj name="padlock" w={190} style={{ position: "absolute", left: 145, top: 150 + drop + bounce }} />
      </div>
      <CutText text="ТСС…" size={90} color="#ffd23f" />
    </Stage>
  );
};

export const AngryProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  return (
    <Stage scale={w.scale} top={340} rot={Math.sin(w.t * 40) * 4}>
      <div style={{ position: "relative", width: 520, height: 360 }}>
        <Obj name="burst" w={500} style={{ position: "absolute", left: 10, top: -10, transform: `rotate(${w.t * 60}deg)`, filter: "hue-rotate(-30deg) saturate(1.4) drop-shadow(0 18px 18px rgba(0,0,0,0.5))" }} />
        <div style={{ position: "absolute", left: 60, top: 80 }}>
          <CutText text="!!!" size={230} color="#ff3b30" />
        </div>
      </div>
    </Stage>
  );
};

export const BigNumber: React.FC<Win & { readonly text: string }> = ({ at, until, text }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  return (
    <Stage scale={w.scale} top={350} rot={-4}>
      <div style={{ position: "relative", width: 640, height: 400, display: "grid", placeItems: "center" }}>
        <Obj name="burst" w={560} style={{ position: "absolute", transform: `rotate(${-w.t * 30}deg)` }} />
        <div style={{ position: "relative" }}>
          <CutText text={text} size={150} color="#ff5a4d" />
        </div>
      </div>
    </Stage>
  );
};

export const BeforeAfterProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  const n = Math.round(interpolate(w.t, [0.4, 1.1], [13, 41], clamp));
  return (
    <Stage scale={w.scale} top={350} rot={-2}>
      <CutText text="БЫЛО 13 ГБ" size={96} color="#ff9d5c" />
      <Img src={img("arrow")} style={{ width: 120, filter: "drop-shadow(0 12px 12px rgba(0,0,0,0.5))" }} />
      <CutText text={`СТАЛО ${n} ГБ`} size={110} color="#7ddc6a" />
    </Stage>
  );
};

export const GeniusProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  return (
    <Stage scale={w.scale} top={350} rot={Math.sin(w.t * 8) * 4}>
      <div style={{ position: "relative", width: 640, height: 220 }}>
        <Obj name="sparkles" w={300} style={{ position: "absolute", left: -10, top: -40, transform: `scale(${1 + Math.sin(w.t * 10) * 0.08})` }} />
        <Obj name="medal" w={200} style={{ position: "absolute", left: 220, top: -80, transform: `rotate(${Math.sin(w.t * 6) * 8}deg)` }} />
        <Obj name="sparkles" w={260} style={{ position: "absolute", left: 360, top: -10, transform: `scale(${1 + Math.sin(w.t * 9 + 2) * 0.08})` }} />
      </div>
      <CutText text="ГЕНИЙ!" size={150} color="#ffd23f" />
    </Stage>
  );
};

export const CtaProp: React.FC<Win> = ({ at, until }) => {
  const w = useWin(at, until);
  if (!w.visible) return null;
  const bob = Math.abs(Math.sin(w.t * 6)) * 18;
  return (
    <Stage scale={w.scale} top={350} rot={-2}>
      <CutText text="ГАЙД В ОПИСАНИИ" size={104} color="#ffd23f" />
      <div style={{ display: "flex", alignItems: "center", gap: 28, transform: `translateY(${bob}px)` }}>
        <Obj name="arrow" w={110} />
        <CutText text="СОХРАНИ" size={100} color="#ff5a4d" />
        <Obj name="bookmark" w={80} />
      </div>
    </Stage>
  );
};
