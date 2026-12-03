// EDEN NYE 27 — Motion Poster (15 c). Раскадровка: clients/bali-nye/motion-poster/STORYBOARD.md
// Правила анимации: clients/bali-nye/motion-poster/EDEN-MOTION-RULES.md
import React from "react";
import {
  AbsoluteFill,
  Easing,
  OffthreadVideo,
  interpolate,
  staticFile,
  useCurrentFrame,
} from "remotion";

export const EDEN_FPS = 30;
export const EDEN_FRAMES = 210; // 7 с (Олег 02.12)

const FONT_CSS = `@font-face{font-family:EdenArchivo;src:url(${staticFile("eden/Archivo.ttf")});font-weight:100 900;font-stretch:62% 125%}
@font-face{font-family:EdenInter;src:url(${staticFile("eden/Inter.ttf")});font-weight:100 900}`;

const S = (sec: number) => Math.round(sec * EDEN_FPS);
const OUT = Easing.bezier(0.16, 1, 0.3, 1); // мягкий «экспо» выход — единый для всего
const IN = Easing.bezier(0.7, 0, 0.84, 0);

type Style = "head" | "sub" | "small";
const STYLE: Record<Style, React.CSSProperties> = {
  head: {
    fontFamily: "EdenArchivo",
    fontVariationSettings: '"wght" 900, "wdth" 125',
    letterSpacing: "-0.01em",
    lineHeight: 0.98,
  },
  sub: {
    fontFamily: "EdenArchivo",
    fontVariationSettings: '"wght" 800, "wdth" 125',
    letterSpacing: "0.01em",
    lineHeight: 1.05,
  },
  small: {
    fontFamily: "EdenInter",
    fontWeight: 500,
    letterSpacing: "0.32em",
    lineHeight: 1.2,
  },
};

// v3 (правки Олега 01.12): афиша стоит с первого кадра; меняются слои информации,
// а не появляются надписи по одной. Ориентир — анимированная афиша кампании 2025 (№04).

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
// v5 (Олег 02.12): текст темнее — приглушённый белый, свечение слабее
const GLOW = "0 0 10px rgba(200,220,255,0.22), 0 0 26px rgba(120,160,220,0.18)";
const W = "#d6dfeb";

const txt = (s: Style, size: number, extra: React.CSSProperties = {}): React.CSSProperties => ({
  ...STYLE[s], fontSize: size, color: W, whiteSpace: "nowrap", textShadow: GLOW, ...extra,
});

// Смена слоя: строки уходят и входят внахлёст, каждая со сдвигом, через расфокус и
// дрейф по вертикали — одна строка «перетекает» в следующую, а не появляется по клику.
const swap = (f: number, at: number, i: number, dirIn: number) => {
  const k = at; // все строки вместе, без лесенки
  const outP = interpolate(f, [k, k + 14], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const inP = interpolate(f, [k + 12, k + 30], [0, 1], { ...clamp, easing: Easing.inOut(Easing.sin) });
  return { outP, inP, dirIn };
};

type Row = { t: string; s: Style; size: number; gap?: number; ls?: string };

// Слой строк; visible(f, i) даёт [0..1] прозрачности и сдвиг
const Rows: React.FC<{ rows: Row[]; vis: (i: number) => { a: number; y: number; b: number } }> = ({ rows, vis }) => (
  <>
    {rows.map((r, i) => {
      const v = vis(i);
      if (v.a <= 0.001) return <div key={i} style={{ height: 0 }} />;
      return (
        <div key={i} style={{ paddingTop: r.gap ?? 0 }}>
          <div style={{ ...txt(r.s, r.size, r.ls ? { letterSpacing: r.ls } : {}), opacity: v.a, transform: `translateY(${v.y}px)`, filter: `blur(${v.b}px)` }}>{r.t}</div>
        </div>
      );
    })}
  </>
);

// v7 (Олег 02.12, 14:05): «·» вместо «&» (амперсанд в этом шрифте не смотрится);
// дата и слоган отделены от первых двух строк; текст меняется один раз на 3-й секунде; ролик 7 с
const INFO_A: Row[] = [
  { t: "5 DJs · 2 DANCE FLOORS", s: "sub", size: 40 },
  { t: "LIVE MUSIC · SPECIAL PERFORMANCES", s: "sub", size: 36, gap: 10, ls: "0" },
  { t: "31.12 · BALI, CANGGU", s: "sub", size: 40, gap: 44 },
];
const INFO_B: Row[] = [
  { t: "8 PM – 6 AM", s: "sub", size: 40 },
  { t: "PRIVATE VILLA", s: "sub", size: 40, gap: 10 },
  { t: "CELEBRATE IN PARADISE", s: "sub", size: 36, gap: 44 },
  { t: "UNTIL SUNRISE", s: "sub", size: 36, gap: 6 },
];

const TOGGLES = [S(3.0)];

export const EdenMotionPoster: React.FC = () => {
  const f = useCurrentFrame();
  // композиция «дышит» с камерой: на пике наезда заголовок уходит выше и мельче, чтобы не лечь на глаз
  const push = 0.9 * interpolate(f, [0, S(1.5), S(9.5), S(14.6), S(15)], [0, 0, 1, 0, 0], { ...clamp, easing: Easing.inOut(Easing.sin) });
  const titleY = 500 - push * 290;
  const titleS = 1 - push * 0.34;
  // неоновое мерцание заголовка (как в рефе №04), только в моменты смены слоя
  const flick = (at: number) => {
    const d = f - at;
    if (d < 0 || d > 20) return 1;
    return 1 - 0.22 * Math.sin((Math.PI * d) / 20);
  };
  const tf = TOGGLES.reduce((m, t) => m * flick(t), 1);

  // строка i слоя: показан ли слой после каждого переключения; переход — расфокус + дрейф
  const vis = (startsVisible: boolean) => (i: number) => {
    let on = startsVisible ? 1 : 0;
    let y = 0, b = 0;
    for (const t of TOGGLES) {
      const w = swap(f, t, i, 1);
      const goingOut = on === 1;
      const p = goingOut ? w.outP : w.inP;
      if (p <= 0) break;
      if (p >= 1) { on = 1 - on; continue; }
      const a = goingOut ? 1 - p : p;
      y = 0; // v8 (Олег 14:13): без съезда — текст растворяется и проявляется на месте
      b = goingOut ? p * 6 : (1 - p) * 6;
      return { a, y, b };
    }
    return { a: on, y, b };
  };

  return (
    <AbsoluteFill style={{ backgroundColor: "#0b2a5c" }}>
      <style>{FONT_CSS}</style>
      <OffthreadVideo src={staticFile("eden/bg15.mp4")} muted />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,18,48,0.6) 0%, rgba(4,18,48,0.22) 22%, rgba(4,18,48,0) 36%, rgba(4,18,48,0) 58%, rgba(4,18,48,0.35) 74%, rgba(4,18,48,0.66) 100%)" }} />

      {/* Заголовок афиши — стоит всегда */}
      <div style={{ position: "absolute", left: 0, right: 0, top: titleY, transform: `translateY(-50%) scale(${titleS})`, display: "flex", flexDirection: "column", alignItems: "center", opacity: tf }}>
        <div style={txt("head", 150)}>EDEN</div>
        <div style={txt("head", 150)}>NYE 27</div>
        <div style={{ ...txt("small", 30), marginTop: 16 }}>BY RESONANCE</div>
      </div>

      {/* Информационный слой: A (с первого кадра) ⇄ B (время и рассвет), одно место — одна сетка */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1520, transform: "translateY(-50%)", display: "grid", justifyItems: "center" }}>
        <div style={{ gridArea: "1/1", display: "flex", flexDirection: "column", alignItems: "center" }}>
          <Rows rows={INFO_A} vis={vis(true)} />
        </div>
        <div style={{ gridArea: "1/1", display: "flex", flexDirection: "column", alignItems: "center" }}>
          <Rows rows={INFO_B} vis={vis(false)} />
        </div>
      </div>

    </AbsoluteFill>
  );
};
