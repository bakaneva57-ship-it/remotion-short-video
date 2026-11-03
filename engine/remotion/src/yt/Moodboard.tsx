import React from "react";
import { AbsoluteFill, continueRender, delayRender, Img, staticFile } from "remotion";

const ONEST = "Body, sans-serif";
// Только шрифты из библиотеки «монтаж/fonts»: Druk Heavy (крупное) и Evolventa Bold (мелкое, субтитры)
const FontGate: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [handle] = React.useState(() => delayRender("fonts"));
  React.useEffect(() => {
    const fs = [
      new FontFace("Display", `url(${staticFile("yt/fonts/DrukCyr-Heavy.ttf")})`),
      new FontFace("Body", `url(${staticFile("yt/fonts/Evolventa-Bold.otf")})`),
    ];
    Promise.all(fs.map((f) => f.load()))
      .then((l) => {
        l.forEach((f) => document.fonts.add(f));
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [handle]);
  return <>{children}</>;
};
const INK = "#141210";
const CREAM = "#F6EEDF";
const RED = "#E5352B";
const GRID =
  "linear-gradient(rgba(20,18,16,.07) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(20,18,16,.07) 1.5px, transparent 1.5px)";

export type MBProps = { kind: string };

// Субтитры как у Милены: маленькая строка + крупная, без плашки, мягкое свечение.
// cx/w — где по горизонтали стоит блок (по умолчанию центр кадра).
const Subs: React.FC<{ small: string; big: string; y?: number; cx?: number; w?: number; bigSize?: number; color?: string }> = ({ small, big, y = 800, cx = 960, w = 1400, bigSize = 112, color = "#f6ead7" }) => (
  <div
    style={{
      position: "absolute",
      left: cx - w / 2,
      width: w,
      top: y,
      textAlign: "center",
      color,
      textShadow: "0 0 26px rgba(0,0,0,.7), 0 4px 16px rgba(0,0,0,.7)",
    }}
  >
    <div style={{ fontFamily: ONEST, fontSize: 50, opacity: 0.95 }}>{small}</div>
    <div style={{ fontFamily: "Display, sans-serif", textTransform: "uppercase", fontSize: bigSize, lineHeight: 1.05 }}>{big}</div>
  </div>
);

const Frame: React.FC<{ src: string; w: number; rot?: number; border?: string; cx?: number; style?: React.CSSProperties }> = ({ src, w, rot = 0, border = "6px solid #fff", cx = 960, style }) => (
  <div
    style={{
      position: "absolute",
      left: cx - w / 2,
      width: w,
      border,
      borderRadius: 14,
      overflow: "hidden",
      lineHeight: 0,
      boxShadow: "0 40px 90px rgba(0,0,0,.45)",
      transform: `rotate(${rot}deg)`,
      ...style,
    }}
  >
    <Img src={staticFile(src)} style={{ width: "100%", display: "block" }} />
  </div>
);

const Big: React.FC<{ children: React.ReactNode; size: number; top: number; cx?: number; w?: number; color?: string; style?: React.CSSProperties }> = ({ children, size, top, cx = 960, w = 1800, color = "#fff", style }) => (
  <div
    style={{
      position: "absolute",
      left: cx - w / 2,
      width: w,
      top,
      textAlign: "center",
      fontFamily: "Display, sans-serif",
      textTransform: "uppercase",
      lineHeight: 0.95,
      fontSize: size,
      color,
      ...style,
    }}
  >
    {children}
  </div>
);

const Line: React.FC<{ children: React.ReactNode; top: number; size: number; color: string }> = ({ children, top, size, color }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: ONEST, fontSize: size, color }}>{children}</div>
);

const DarkDots: React.FC = () => (
  <AbsoluteFill
    style={{
      background: "radial-gradient(ellipse at 50% 40%, #1b1b22 0%, #0c0c10 80%)",
      backgroundImage: "radial-gradient(rgba(255,255,255,.13) 1.6px, transparent 1.7px), radial-gradient(ellipse at 50% 40%, #1b1b22 0%, #0c0c10 80%)",
      backgroundSize: "44px 44px, 100% 100%",
    }}
  />
);

export const Moodboard: React.FC<MBProps> = ({ kind }) => {
  const photo = (src: string, dark = 0) => (
    <AbsoluteFill>
      <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: `brightness(${1 - dark})` }} />
    </AbsoluteFill>
  );
  let body: React.ReactNode = null;
  if (kind === "1") {
    // лицо слева-сверху (y 130–440): субтитры ниже лица
    body = (
      <>
        {photo("yt/mb_hook.jpg", 0.18)}
        <Subs small="Этот ролик смонтировала" big="не я" y={780} />
      </>
    );
  } else if (kind === "2") {
    body = (
      <>
        <AbsoluteFill>
          <Img src={staticFile("yt/mb_hook.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(34px) brightness(.32) saturate(1.15)", transform: "scale(1.15)" }} />
        </AbsoluteFill>
        <Big size={150} top={230} color="#ffffffcc" style={{ textDecoration: "line-through", textDecorationColor: RED, textDecorationThickness: 12 }}>«Одна кнопка»</Big>
        <Big size={300} top={390}>Кнопки <span style={{ color: RED }}>нет</span></Big>
        <div style={{ position: "absolute", left: 810, top: 730, width: 300, height: 225, borderRadius: 14, border: "6px solid #fff", background: "linear-gradient(135deg,#2a2a33,#15151b)", display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: ONEST, fontSize: 30, transform: "rotate(-4deg)", boxShadow: "0 40px 90px rgba(0,0,0,.45)" }}>▶ мем-видео</div>
      </>
    );
  } else if (kind === "3") {
    // вставка поднята и уменьшена, текст ниже и не касается её; тёмный текст на кремовом
    body = (
      <>
        <AbsoluteFill style={{ background: CREAM, backgroundImage: GRID, backgroundSize: "230px 250px" }} />
        <Frame src="yt/stock/b3.jpg" w={880} rot={-1.2} border={`6px solid ${INK}`} style={{ top: 60 }} />
        <Big size={140} top={650} color={INK}>Раньше — всё руками</Big>
        <div style={{ position: "absolute", left: 0, right: 0, top: 830, textAlign: "center", fontFamily: "Display, sans-serif", fontSize: 50, color: INK, textTransform: "uppercase", letterSpacing: "0.04em" }}>
          съёмка · <span style={{ textDecoration: "line-through", textDecorationColor: RED, textDecorationThickness: 6 }}>CapCut</span> · субтитры · нарезка · вставки
        </div>
      </>
    );
  } else if (kind === "4") {
    // лицо слева (x 500–830, y 100–330): окно и субтитры в правой свободной половине
    body = (
      <>
        {photo("yt/mb_now.jpg", 0.3)}
        <div
          style={{
            position: "absolute",
            left: 1010,
            top: 110,
            width: 760,
            borderRadius: 18,
            background: "#201f1d",
            border: "2px solid rgba(255,255,255,.18)",
            boxShadow: "0 40px 90px rgba(0,0,0,.5)",
            padding: "22px 28px",
            fontFamily: ONEST,
            color: "#fff",
          }}
        >
          <div style={{ fontSize: 26, color: "#D97757", marginBottom: 10 }}>● Claude</div>
          <div style={{ fontSize: 36, lineHeight: 1.25 }}>Хей, Клод, смонтируй, собери, сделай вот так-то ▍</div>
        </div>
        <Subs small="Сейчас пока я готовлю" big="Клод монтирует" y={470} cx={1390} w={860} bigSize={96} />
      </>
    );
  } else if (kind === "5") {
    body = (
      <>
        <DarkDots />
        <Frame src="yt/ref-davinci.jpg" w={1000} rot={1} border="4px solid rgba(255,255,255,.22)" style={{ top: 80 }} />
        <Big size={150} top={720}>Чужой ролик</Big>
        <Line top={900} size={46} color="#d6d2c8">разобрать на части и взять приёмы</Line>
      </>
    );
  } else if (kind === "6") {
    body = (
      <>
        <AbsoluteFill style={{ background: CREAM, backgroundImage: GRID, backgroundSize: "230px 250px" }} />
        <Big size={150} top={200} color={RED}>Правило №1</Big>
        <Big size={420} top={330} color={INK}>1 минута</Big>
        <div style={{ position: "absolute", left: 220, right: 220, top: 800, display: "flex", gap: 8 }}>
          {Array.from({ length: 48 }, (_, i) => (
            <div key={i} style={{ flex: 1, height: 70, background: i < 2 ? RED : "rgba(20,18,16,.16)", borderRadius: 6 }} />
          ))}
        </div>
        <Line top={900} size={44} color={INK}>маленький отрезок для нейронки</Line>
      </>
    );
  } else if (kind === "7") {
    // акцент красный из палитры (зелёный убран)
    body = (
      <>
        <DarkDots />
        <Big size={150} top={240} color="#ffffffcc">Платное — только после</Big>
        <Big size={430} top={360} color={RED}>«Да»</Big>
        <Line top={850} size={50} color="#d6d2c8">чтобы случайно не сжечь кучу кредитов</Line>
      </>
    );
  } else {
    // лицо слева (x 300–840, y 0–560): рамка и тексты справа
    body = (
      <>
        {photo("yt/mb_first.jpg", 0.4)}
        <Frame src="yt/mb_draft2.jpg" w={800} rot={-2} border="10px solid #111" cx={1400} style={{ top: 90 }} />
        <Big size={84} top={620} cx={1400} w={900} color="#fff" style={{ textShadow: "0 6px 24px rgba(0,0,0,.7)" }}>Первая версия:<br />шаблонно</Big>
        <Subs small="не очень круто, странно," big="не впопад" y={830} bigSize={92} />
      </>
    );
  }
  return (
    <FontGate>
      <AbsoluteFill>{body}</AbsoluteFill>
    </FontGate>
  );
};
