import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { REEL_FONT } from "../reel80/font";

// «Картонный» реквизит: кусочки бумаги и картона с фактурой, тенью и скотчем (под бумажных персонажей).
const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

export const NOISE = `url("data:image/svg+xml;utf8,${encodeURIComponent(
  "<svg xmlns='http://www.w3.org/2000/svg' width='300' height='300'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' seed='7'/><feColorMatrix values='0 0 0 0 0.3  0 0 0 0 0.2  0 0 0 0 0.1  0 0 0 0.55 0'/></filter><rect width='300' height='300' filter='url(#n)'/></svg>",
)}")`;

export const Paper: React.FC<{
  readonly color: string;
  readonly depth?: string;
  readonly radius?: number;
  readonly style?: React.CSSProperties;
  readonly children?: React.ReactNode;
}> = ({ color, depth = "#8a5f33", radius = 14, style, children }) => (
  <div
    style={{
      position: "relative",
      background: color,
      borderRadius: radius,
      boxShadow: `0 6px 0 ${depth}, 0 22px 28px rgba(0,0,0,0.45)`,
      ...style,
    }}
  >
    <div style={{ position: "absolute", inset: 0, borderRadius: radius, backgroundImage: NOISE, mixBlendMode: "multiply", opacity: 0.5, pointerEvents: "none" }} />
    <div style={{ position: "absolute", inset: 5, borderRadius: radius - 4, border: "3px dashed rgba(255,255,255,0.55)", pointerEvents: "none" }} />
    <div style={{ position: "relative" }}>{children}</div>
  </div>
);

export const Tape: React.FC<{ readonly left: string; readonly rot: number }> = ({ left, rot }) => (
  <div style={{ position: "absolute", top: -22, left, width: 130, height: 46, background: "rgba(255,244,190,0.78)", transform: `rotate(${rot}deg)`, boxShadow: "0 3px 6px rgba(0,0,0,0.25)", zIndex: 2 }} />
);

// Появление карточки: вылет с «пружиной», уход сжатием.
export const useCard = (at: number, until: number) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const inS = spring({ frame: frame - at * FPS, fps, config: { damping: 9, stiffness: 150 } });
  const out = interpolate(t, [until - 0.2, until], [1, 0], clamp);
  return { visible: t >= at && t <= until, scale: inS * out, t: t - at };
};

export const Wrap: React.FC<{ readonly scale: number; readonly rot: number; readonly top: number; readonly children: React.ReactNode }> = ({ scale, rot, top, children }) => (
  <div style={{ position: "absolute", left: 540, top, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${scale})`, transformOrigin: "50% 50%" }}>{children}</div>
);

// «Память заполнена»: полоска заполняется красным до края
export const MemoryCard: React.FC<{ readonly at: number; readonly until: number }> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const fill = interpolate(c.t, [0.2, 1.0], [0.35, 1], clamp);
  return (
    <Wrap scale={c.scale} rot={-3} top={330}>
      <Tape left="40px" rot={-6} />
      <Paper color="#d9ad72" style={{ width: 760, padding: "34px 40px 40px", fontFamily: REEL_FONT }}>
        <div style={{ fontSize: 64, fontWeight: 900, color: "#3b2410", textAlign: "center" }}>ПАМЯТЬ</div>
        <div style={{ marginTop: 18, height: 70, borderRadius: 12, background: "#f3e6cc", boxShadow: "inset 0 5px 0 rgba(0,0,0,0.18)", overflow: "hidden" }}>
          <div style={{ width: `${fill * 100}%`, height: "100%", background: "#e03b2e", boxShadow: "inset 0 -8px 0 rgba(0,0,0,0.2)" }} />
        </div>
        <div style={{ marginTop: 16, fontSize: 52, fontWeight: 900, color: "#b3261c", textAlign: "center" }}>ЗАПОЛНЕНА!</div>
      </Paper>
    </Wrap>
  );
};

// Бирка «14 ГБ»
export const SizeTag: React.FC<{ readonly at: number; readonly until: number; readonly label: string }> = ({ at, until, label }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={-7} top={360}>
      <Paper color="#e04a36" depth="#8e2418" radius={20} style={{ padding: "6px 64px", fontFamily: REEL_FONT }}>
        <div style={{ position: "absolute", left: 22, top: "50%", width: 28, height: 28, marginTop: -14, borderRadius: "50%", background: "#3a2410", boxShadow: "inset 0 4px 0 rgba(0,0,0,0.5)" }} />
        <div style={{ fontSize: 190, fontWeight: 900, color: "#fff4e0", textShadow: "0 8px 0 rgba(0,0,0,0.25)", paddingLeft: 20 }}>{label}</div>
      </Paper>
    </Wrap>
  );
};

// Корзина с бумажными комками, которые падают внутрь
export const TrashCard: React.FC<{ readonly at: number; readonly until: number }> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  const balls = [0, 1, 2, 3];
  return (
    <Wrap scale={c.scale} rot={3} top={380}>
      <div style={{ position: "relative", width: 520, height: 520, fontFamily: REEL_FONT }}>
        {balls.map((i) => {
          const f = interpolate(c.t, [0.15 + i * 0.14, 0.55 + i * 0.14], [-260, 40], clamp);
          return <div key={i} style={{ position: "absolute", left: 120 + i * 80, top: f, width: 90, height: 90, borderRadius: "50%", background: "radial-gradient(circle at 30% 30%, #fff, #d8cfbf 70%, #a89a84)", boxShadow: "0 6px 12px rgba(0,0,0,0.35)", transform: `rotate(${i * 40}deg)` }} />;
        })}
        <div style={{ position: "absolute", left: 40, top: 150, width: 440, height: 360, clipPath: "polygon(0 0, 100% 0, 88% 100%, 12% 100%)", background: "#3d6fb5", boxShadow: "0 22px 28px rgba(0,0,0,0.45)" }}>
          <div style={{ position: "absolute", inset: 0, backgroundImage: NOISE, mixBlendMode: "multiply", opacity: 0.5 }} />
          {[70, 150, 230].map((x) => (
            <div key={x} style={{ position: "absolute", left: x + 30, top: 30, width: 10, height: 300, background: "rgba(255,255,255,0.22)" }} />
          ))}
        </div>
        <div style={{ position: "absolute", left: 20, top: 128, width: 480, height: 40, borderRadius: 10, background: "#5b8bd0", boxShadow: "0 6px 0 #284a7a" }} />
        <div style={{ position: "absolute", left: 120, top: 300, width: 280, padding: "6px 0", textAlign: "center", fontSize: 54, fontWeight: 900, color: "#3b2410", background: "#f3e6cc", borderRadius: 10, boxShadow: "0 5px 0 #b9a37c", transform: "rotate(-3deg)" }}>КОРЗИНА</div>
      </div>
    </Wrap>
  );
};

// «?!» из жёлтого картона
export const QuestionCard: React.FC<{ readonly at: number; readonly until: number }> = ({ at, until }) => {
  const c = useCard(at, until);
  if (!c.visible) return null;
  return (
    <Wrap scale={c.scale} rot={Math.sin(c.t * 14) * 4} top={350}>
      <Paper color="#ffd23f" depth="#a8780a" radius={26} style={{ padding: "0 70px", fontFamily: REEL_FONT }}>
        <div style={{ fontSize: 260, fontWeight: 900, color: "#e03b2e", textShadow: "0 8px 0 rgba(0,0,0,0.2)" }}>?!</div>
      </Paper>
    </Wrap>
  );
};
