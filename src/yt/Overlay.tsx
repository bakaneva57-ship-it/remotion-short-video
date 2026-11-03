import { loadFont } from "@remotion/google-fonts/Onest";
import { FontGate } from "./Fonts";
import React from "react";
import { BeforeScene, ButtonScene, MemeStage, RolesScene } from "./Scene3D";
import {
  AbsoluteFill,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";

const { fontFamily } = loadFont("normal", {
  weights: ["500", "700", "800"],
  subsets: ["cyrillic", "latin"],
});

export type Ev = { t: Record<string, number>; end: number };
export type Props = { ev: Record<string, Ev>; faces?: [number, number, number][] };

// [время, левый край, правый край] лица; плашка никогда не заходит на лицо
export const FacesCtx = React.createContext<[number, number, number][]>([]);

// Стиль как в рилсах: чистый гротеск без обводки, тёмные скруглённые плашки,
// эмодзи-иконки, ключевое слово выделено рамкой «как выделенный текст».
export const SEL = "#141210";
export const ORANGE = "#E5352B";
export const GREEN = "#12975B";
export const RED = "#E5352B";
const X0 = 1130;
const W = 720;
export const EMOJI = '"Apple Color Emoji","Segoe UI Emoji",sans-serif';

export const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return { f, fps, s: f / fps };
};

export const prog = (s: number, a: number, b: number) =>
  interpolate(s, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

export const Card: React.FC<{
  at: number;
  end: number;
  top: number;
  children: React.ReactNode;
  w?: number;
}> = ({ at, end, top, children, w = W }) => {
  const { f, fps, s } = useT();
  const faces = React.useContext(FacesCtx);
  if (s < at || s > end) return null;
  let left = X0;
  let width = w;
  const live = faces.filter(([t]) => t >= at - 0.3 && t <= end + 0.1);
  if (live.length) {
    const x0 = Math.min(...live.map((q) => q[1]));
    const x1 = Math.max(...live.map((q) => q[2]));
    const right = 1860 - (x1 + 50);
    const leftSpace = x0 - 50 - 60;
    if (right >= 520) {
      width = Math.min(w, right);
      left = 1860 - width;
    } else if (leftSpace >= 520) {
      width = Math.min(w, leftSpace);
      left = 60;
    } else {
      width = 520;
      left = 1860 - 520;
    }
  }
  const p = spring({ frame: f - at * fps, fps, config: { damping: 15, stiffness: 150 } });
  const out = interpolate(s, [end - 0.25, end], [1, 0], { extrapolateLeft: "clamp" });
  return (
    <div
      style={{
        position: "absolute",
        left,
        top,
        width,
        background: "#FFFDF6",
        borderRadius: 28,
        padding: "30px 38px",
        border: "4px solid #141210",
        boxShadow: "9px 9px 0 #E5352B",
        fontFamily: `Display, ${fontFamily}`,
        color: "#141210",
        opacity: Math.min(1, p * 1.6) * out,
        transform: `translateY(${(1 - p) * 40}px) scale(${0.94 + 0.06 * p})`,
      }}
    >
      {children}
    </div>
  );
};

export const Icon: React.FC<{ children: string; size?: number }> = ({ children, size = 64 }) => (
  <div style={{ fontFamily: EMOJI, fontSize: size, lineHeight: 1, marginBottom: 14 }}>{children}</div>
);

// слово выделено рамкой с угловыми точками (как в референсе)
export const Sel: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => {
  const { f, fps, s } = useT();
  const p = spring({ frame: f - at * fps, fps, config: { damping: 18, stiffness: 160 } });
  const on = s >= at;
  const dot = (pos: React.CSSProperties) => (
    <span style={{ position: "absolute", width: 10, height: 10, borderRadius: 5, background: SEL, ...pos }} />
  );
  return (
    <span style={{ position: "relative", display: "inline-block", padding: "0 10px", margin: "0 -4px" }}>
      <span
        style={{
          position: "absolute",
          inset: 0,
          border: `2.5px solid ${SEL}`,
          background: "rgba(236,122,178,.55)",
          borderRadius: 4,
          opacity: on ? p : 0,
          transform: `scaleX(${on ? 0.4 + 0.6 * p : 0.4})`,
          transformOrigin: "left center",
        }}
      />
      {on && p > 0.6 && (
        <>
          {dot({ left: -5, top: -5 })}
          {dot({ right: -5, bottom: -5 })}
        </>
      )}
      <span style={{ position: "relative" }}>{children}</span>
    </span>
  );
};

// слова появляются по одному на своём таймкоде
export const Words: React.FC<{ items: [string, number][]; size: number; weight?: number }> = ({
  items,
  size,
  weight = 700,
}) => {
  const { s } = useT();
  return (
    <div style={{ fontSize: size, fontWeight: weight, lineHeight: 1.22 }}>
      {items.map(([w, at], i) => {
        const p = prog(s, at, at + 0.18);
        return (
          <span
            key={i}
            style={{ display: "inline-block", marginRight: 12, opacity: p, transform: `translateY(${(1 - p) * 14}px)` }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

export const Pill: React.FC<{ children: React.ReactNode; on?: boolean }> = ({ children, on = true }) => (
  <span
    style={{
      display: "inline-block",
      padding: "8px 20px",
      borderRadius: 999,
      background: on ? "rgba(20,18,16,.14)" : "rgba(20,18,16,.07)",
      fontSize: 28,
      fontWeight: 700,
      color: on ? "#141210" : "#9b9488",
      marginRight: 10,
      marginTop: 10,
    }}
  >
    {children}
  </span>
);

export const Bar: React.FC<{ p: number; color?: string }> = ({ p, color = ORANGE }) => (
  <div style={{ height: 14, background: "rgba(20,18,16,.14)", borderRadius: 7, overflow: "hidden", marginTop: 16 }}>
    <div style={{ width: `${p * 100}%`, height: "100%", background: color, borderRadius: 7 }} />
  </div>
);

// 1. «Этот ролик смонтировала не я»
const Hook: React.FC<{ e: Ev }> = ({ e }) => {
  const { s } = useT();
  return (
    <Card at={e.t.a} end={e.end} top={120}>
      <Icon>🎬</Icon>
      <Words
        size={54}
        items={[
          ["Этот", e.t.a],
          ["ролик", e.t.a + 0.28],
          ["смонтировала", e.t.b],
        ]}
      />
      <div style={{ fontSize: 100, fontWeight: 800, marginTop: 4, opacity: prog(s, e.t.c, e.t.c + 0.15) }}>
        <Sel at={e.t.c}>не я</Sel>
      </div>
    </Card>
  );
};

// 2. Кнопка → «кнопки нет»
const Button: React.FC<{ e: Ev }> = ({ e }) => {
  const { f, fps, s } = useT();
  const press = interpolate(s, [e.t.click - 0.12, e.t.click, e.t.click + 0.12], [1, 0.92, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const gone = spring({ frame: f - e.t.no * fps, fps, config: { damping: 18 } });
  const cur = interpolate(s, [e.t.say, e.t.click], [160, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <>
      <Card at={e.t.say} end={e.t.no + 0.4} top={560}>
        <div style={{ position: "relative", display: "inline-block", transform: `scale(${press})` }}>
          <div
            style={{
              background: "white",
              color: "#111",
              fontSize: 54,
              fontWeight: 800,
              padding: "20px 44px",
              borderRadius: 999,
              position: "relative",
              opacity: 1 - gone * 0.55,
            }}
          >
            <span style={{ fontFamily: EMOJI }}>✨</span> Одна кнопка
            {gone > 0.03 && (
              <span
                style={{
                  position: "absolute",
                  left: 28,
                  top: "50%",
                  height: 6,
                  width: `calc(${gone * 100}% - 56px)`,
                  background: RED,
                  borderRadius: 3,
                }}
              />
            )}
          </div>
          <svg width="48" height="58" viewBox="0 0 24 28" style={{ position: "absolute", right: -16 + cur, bottom: -34 + cur * 0.6 }}>
            <path d="M2 1 L2 22 L8 17 L12 26 L16 24 L12 15 L20 15 Z" fill="white" stroke="#111" strokeWidth="2" />
          </svg>
        </div>
      </Card>
      <Card at={e.t.no} end={e.end} top={110}>
        <Icon>🚫</Icon>
        <div style={{ fontSize: 84, fontWeight: 800, lineHeight: 1.05 }}>
          <Sel at={e.t.no + 0.15}>Кнопки нет</Sel>
        </div>
        <div style={{ fontSize: 38, fontWeight: 500, color: "#6b655b", marginTop: 14, opacity: prog(s, e.t.instead, e.t.instead + 0.2) }}>
          но вот что есть вместо неё →
        </div>
      </Card>
    </>
  );
};

// 3. Результат / сломалось
const Broken: React.FC<{ e: Ev }> = ({ e }) => {
  const { s } = useT();
  const shake = s > e.t.broke && s < e.t.broke + 0.45 ? Math.sin(s * 80) * 6 : 0;
  return (
    <>
      <Card at={e.t.result} end={e.end} top={130}>
        <Icon>✅</Icon>
        <div style={{ fontSize: 60, fontWeight: 800 }}>Результат</div>
      </Card>
      <div style={{ transform: `translateX(${shake}px)` }}>
        <Card at={e.t.broke} end={e.end} top={400}>
          <Icon>💥</Icon>
          <div style={{ fontSize: 46, fontWeight: 700 }}>сколько раз всё</div>
          <div style={{ fontSize: 92, fontWeight: 800, marginTop: 4 }}>
            <Sel at={e.t.broke + 0.1}>сломалось</Sel>
          </div>
        </Card>
      </div>
    </>
  );
};

// 4. «Даша — просто домохозяйка»
const Name: React.FC<{ e: Ev }> = ({ e }) => (
  <>
    <Card at={e.t.name} end={e.end} top={120}>
      <div style={{ fontSize: 86, fontWeight: 800, lineHeight: 1 }}>Даша</div>
      <Pill>
        <span style={{ fontFamily: EMOJI }}>🎬</span> ИИ-режиссёр
      </Pill>
      <Pill>нейросети</Pill>
    </Card>
    <Card at={e.t.house} end={e.end} top={470}>
      <div style={{ fontSize: 46, fontWeight: 700 }}>просто</div>
      <div style={{ fontSize: 72, fontWeight: 800 }}>
        <Sel at={e.t.house + 0.15}>домохозяйка</Sel>
      </div>
    </Card>
  </>
);

// 5. Раньше: шаги вручную + уйма времени
const Before: React.FC<{ e: Ev }> = ({ e }) => {
  const { f, fps, s } = useT();
  const items: [string, string, number][] = [
    ["🎥", "Съёмка", e.t.shoot],
    ["✂️", "CapCut", e.t.capcut],
    ["💬", "Субтитры", e.t.subs],
    ["🎞️", "Нарезка", e.t.cut],
    ["🧩", "Вставки", e.t.inserts],
  ];
  const strike = spring({ frame: f - e.t.time * fps, fps, config: { damping: 20 } });
  return (
    <Card at={e.t.head} end={e.end} top={70}>
      <div style={{ fontSize: 40, fontWeight: 800, color: RED, marginBottom: 6 }}>Раньше — всё руками</div>
      {items.map(([ic, name, at]) => {
        const p = prog(s, at, at + 0.25);
        return (
          <div
            key={name}
            style={{
              display: p > 0 ? "flex" : "none",
              alignItems: "center",
              gap: 18,
              marginTop: 10,
              padding: "10px 20px",
              borderRadius: 20,
              background: "rgba(20,18,16,.1)",
              opacity: p,
              transform: `translateX(${(1 - p) * 40}px)`,
              position: "relative",
            }}
          >
            <span style={{ fontFamily: EMOJI, fontSize: 34 }}>{ic}</span>
            <span style={{ fontSize: 34, fontWeight: 700 }}>{name}</span>
            {strike > 0.02 && (
              <span
                style={{
                  position: "absolute",
                  left: 16,
                  top: "50%",
                  height: 4,
                  width: `calc(${strike * 100}% - 32px)`,
                  background: RED,
                  borderRadius: 2,
                }}
              />
            )}
          </div>
        );
      })}
      <div style={{ display: s >= e.t.time ? "block" : "none", marginTop: 20 }}>
        <div style={{ fontSize: 36, fontWeight: 700 }}>
          <span style={{ fontFamily: EMOJI }}>⏳</span> Уйма времени
        </div>
        <Bar p={prog(s, e.t.time, e.end - 0.2)} color={RED} />
      </div>
    </Card>
  );
};

// 6. Сейчас: чат с Клодом
const Now: React.FC<{ e: Ev }> = ({ e }) => {
  const { s } = useT();
  const prompt = "Хей, Клод, смонтируй, собери, сделай вот так-то";
  const k = interpolate(s, [e.t.type0, e.t.type1], [0, prompt.length], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const p = prog(s, e.t.work, e.end - 0.3);
  const steps = ["Нарезка", "Субтитры", "Вставки"];
  return (
    <>
      <Card at={e.t.chat} end={e.end} top={90}>
        <div style={{ fontSize: 38, fontWeight: 800, color: GREEN, marginBottom: 14 }}>Сейчас</div>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 12 }}>
          <div style={{ width: 28, height: 28, borderRadius: 14, background: "#D97757" }} />
          <span style={{ fontSize: 26, fontWeight: 700, color: "#4a453d" }}>Claude</span>
        </div>
        <div
          style={{
            fontSize: 34,
            fontWeight: 500,
            background: "rgba(20,18,16,.12)",
            borderRadius: 22,
            padding: "16px 22px",
            minHeight: 70,
            display: s >= e.t.type0 ? "block" : "none",
          }}
        >
          {prompt.slice(0, Math.floor(k))}
          <span style={{ opacity: Math.floor(s * 3) % 2 }}>▍</span>
        </div>
      </Card>
      <Card at={e.t.work} end={e.end} top={430}>
        <div style={{ fontSize: 34, fontWeight: 700 }}>
          <span style={{ color: ORANGE }}>●</span> Клод монтирует
        </div>
        <Bar p={p} />
        <div style={{ marginTop: 4 }}>
          {steps.map((n, i) => (
            <Pill key={n} on={p > (i + 1) / 3.3}>
              {p > (i + 1) / 3.3 ? "✓ " : ""}
              {n}
            </Pill>
          ))}
        </div>
      </Card>
      <Card at={e.t.me} end={e.end} top={720}>
        <div style={{ fontSize: 44, fontWeight: 800 }}>
          <span style={{ fontFamily: EMOJI }}>🍳</span> А я <Sel at={e.t.me + 0.2}>готовлю</Sel>
        </div>
      </Card>
    </>
  );
};

// 7. Тезис
const Thesis: React.FC<{ e: Ev }> = ({ e }) => (
  <>
    <Card at={e.t.not} end={e.end} top={110}>
      <div style={{ fontSize: 46, fontWeight: 700 }}>ИИ не заменил меня</div>
    </Card>
    <RolesScene edit={e.t.edit} dir={e.t.dir} end={e.end} />
  </>
);

export const Overlay: React.FC<Props> = ({ ev, faces = [] }) => (
  <FacesCtx.Provider value={faces}>
  <FontGate>
  <AbsoluteFill>
    <Hook e={ev.hook} />
    <Broken e={ev.broken} />
    <Name e={ev.name} />
    <Before e={ev.before} />
    <Now e={ev.now} />
    <Thesis e={ev.thesis} />
    <ButtonScene t={ev.button.t} end={ev.button.end} />
    <MemeStage t0={ev.broken.t.broke - 0.1} t1={ev.broken.end} file="f_thisisfine.mp4" caption="Всё сломалось, и я: «нормально»" w={560} ry={8} accent="#E5352B" />
    <BeforeScene t={ev.before.t} end={ev.before.end} />
    <MemeStage t0={ev.now.t.chat - 0.05} t1={ev.now.t.chat + 1.6} file="f_faster.mp4" caption="Пишу Клоду, пока готовлю" w={560} ry={-8} accent="#12975B" />
  </AbsoluteFill>
  </FontGate>
  </FacesCtx.Provider>
);
