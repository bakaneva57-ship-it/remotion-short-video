import React from "react";

// Бумажная аппликация кодом: спальня, героиня-«звезда», палец-сосиска, ночной город.
// Все координаты в системе 1080x1920.

export const C = {
  wall: "#34296f",
  wall2: "#40337f",
  sky: "#1c1b52",
  orange: "#ee8d5c",
  orangeDark: "#d46f3f",
  cream: "#fbf1dc",
  pink: "#e9507a",
  yellow: "#f6c944",
  curtain: "#9b4f93",
  curtainDark: "#7d3b78",
  wood: "#7a4a32",
} as const;

const RAYS = 12;

// Героиня: круглое лицо с лучами-волосами. mood: sleepy | smile | shock.
export const Girl: React.FC<{
  readonly x: number;
  readonly y: number;
  readonly size?: number;
  readonly frame: number;
  readonly mood?: "sleepy" | "smile" | "shock";
}> = ({ x, y, size = 1, frame, mood = "sleepy" }) => {
  const blink = frame % 110 > 104 ? 0.15 : 1;
  const rays = Array.from({ length: RAYS }, (_, i) => {
    const a = (i / RAYS) * 360;
    const wob = Math.sin(frame / 14 + i) * 3;
    const len = mood === "shock" ? 150 : 128;
    return (
      <rect
        key={i}
        x={-17}
        y={-len - 36}
        width={34}
        height={len}
        rx={17}
        fill={C.orange}
        transform={`rotate(${a + wob})`}
      />
    );
  });
  const eyeH = mood === "shock" ? 26 : 14 * blink;
  return (
    <g transform={`translate(${x} ${y}) scale(${size})`}>
      {rays}
      <circle r={72} fill={C.orange} />
      <circle r={72} fill="none" stroke={C.orangeDark} strokeWidth={4} opacity={0.5} />
      <ellipse cx={-26} cy={-6} rx={mood === "shock" ? 14 : 10} ry={eyeH} fill="#3b2433" />
      <ellipse cx={26} cy={-6} rx={mood === "shock" ? 14 : 10} ry={eyeH} fill="#3b2433" />
      <circle cx={-44} cy={16} r={11} fill="#f4a08a" opacity={0.85} />
      <circle cx={44} cy={16} r={11} fill="#f4a08a" opacity={0.85} />
      {mood === "shock" ? (
        <ellipse cx={0} cy={30} rx={11} ry={15} fill="#3b2433" />
      ) : mood === "smile" ? (
        <path d="M -16 22 Q 0 42 16 22" stroke="#3b2433" strokeWidth={5} fill="none" strokeLinecap="round" />
      ) : (
        <path d="M -9 28 Q 0 33 9 28" stroke="#3b2433" strokeWidth={5} fill="none" strokeLinecap="round" />
      )}
    </g>
  );
};

const QUILT = ["#5f86c9", "#f0a3b8", "#f6d27a", "#8cc7a1", "#e87c52", "#b7a3dc", "#f4ecdc"];

export const Bedroom: React.FC<{
  readonly frame: number;
  readonly clock: string;
  readonly mood?: "sleepy" | "smile" | "shock";
  readonly headLift?: number; // подъём головы (px)
  readonly phoneGlow?: boolean;
  readonly bubble?: number; // 0..1 появление облачка «ещё одно видео»
  readonly bang?: number; // 0..1 «!!»
  readonly plane?: { readonly x: number; readonly y: number; readonly r: number; readonly o: number };
}> = ({ frame, clock, mood = "sleepy", headLift = 0, bubble = 0, bang = 0, plane }) => {
  const stars = [
    [330, 330], [450, 300], [610, 340], [720, 310], [770, 430], [340, 450], [560, 420], [690, 500],
  ];
  return (
    <svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="wallg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={C.wall} />
          <stop offset="1" stopColor={C.wall2} />
        </linearGradient>
        <radialGradient id="glow" cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#b9c7ff" stopOpacity="0.55" />
          <stop offset="1" stopColor="#b9c7ff" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="1080" height="1920" fill="url(#wallg)" />
      {/* окно */}
      <rect x={236} y={236} width={608} height={560} rx={10} fill={C.wood} />
      <rect x={262} y={262} width={556} height={508} fill={C.sky} />
      <circle cx={380} cy={400} r={58} fill={C.cream} />
      <circle cx={404} cy={384} r={54} fill={C.sky} />
      {stars.map(([sx, sy], i) => (
        <rect
          key={i}
          x={sx}
          y={sy}
          width={10}
          height={10}
          fill={C.yellow}
          opacity={0.6 + 0.4 * Math.sin(frame / 12 + i * 2)}
          transform={`rotate(45 ${sx + 5} ${sy + 5})`}
        />
      ))}
      <path d="M262 770 V620 h60 v-50 h50 v80 h50 v-70 l40 -40 l40 40 v90 h60 v-40 h60 v-60 h50 v-40 h46 V770 Z" fill="#14133d" />
      {[[330, 640], [400, 600], [560, 600], [660, 690], [740, 600]].map(([wx, wy], i) => (
        <rect key={i} x={wx} y={wy} width={16} height={20} fill={C.yellow} opacity={0.85} />
      ))}
      <rect x={539} y={262} width={12} height={508} fill={C.wood} />
      <rect x={262} y={500} width={556} height={12} fill={C.wood} />
      <rect x={216} y={780} width={648} height={26} rx={6} fill="#8a563b" />
      {/* будильник */}
      <rect x={380} y={724} width={110} height={56} rx={12} fill="#c4492f" />
      <text x={435} y={764} fontSize={36} fontWeight={800} textAnchor="middle" fill={C.cream} fontFamily="Comfortaa">{clock}</text>
      {/* растение */}
      <path d="M600 780 q-10 -50 20 -70 q10 40 -20 70 Z M620 780 q20 -50 56 -52 q-14 42 -56 52 Z" fill="#3e9a63" />
      <rect x={588} y={756} width={64} height={28} rx={6} fill="#d1583a" />
      {/* шторы */}
      <rect x={176} y={206} width={730} height={22} rx={11} fill="#c79b4a" />
      <path d="M180 224 H330 Q316 520 340 900 H180 Z" fill={C.curtain} />
      <path d="M750 224 H900 V900 H740 Q764 520 750 224 Z" fill={C.curtain} />
      <path d="M232 224 Q250 560 236 900 M290 224 Q300 560 290 900 M800 224 Q790 560 800 900 M860 224 Q850 560 860 900" stroke={C.curtainDark} strokeWidth={10} fill="none" opacity={0.7} />
      <rect x={170} y={520} width={170} height={30} rx={15} fill="#c79b4a" />
      <rect x={740} y={520} width={170} height={30} rx={15} fill="#c79b4a" />
      {/* кровать */}
      <rect x={110} y={900} width={860} height={560} rx={36} fill="#6a4030" />
      <rect x={200} y={940} width={680} height={330} rx={70} fill="#8b86d6" />
      <rect x={200} y={940} width={680} height={330} rx={70} fill="none" stroke="#a9a5ea" strokeWidth={6} />
      <g transform={`translate(0 ${-headLift})`}>
        <Girl x={540} y={1010} frame={frame} mood={mood} size={1.15} />
      </g>
      {/* одеяло */}
      <rect x={60} y={1230} width={960} height={720} rx={40} fill="#f4ecdc" />
      {Array.from({ length: 4 }).map((_, r) =>
        Array.from({ length: 5 }).map((__, c) => (
          <rect
            key={`${r}${c}`}
            x={88 + c * 188}
            y={1262 + r * 180}
            width={168}
            height={160}
            rx={14}
            fill={QUILT[(r * 5 + c * 3) % QUILT.length]}
            stroke="#fff6e4"
            strokeWidth={4}
            strokeDasharray="10 8"
          />
        )),
      )}
      {/* руки и телефон */}
      <g>
        <rect x={354} y={1420} width={96} height={290} rx={48} fill={C.orange} transform="rotate(-38 402 1440)" />
        <rect x={632} y={1420} width={96} height={290} rx={48} fill={C.orange} transform="rotate(38 680 1440)" />
        <g transform="translate(540 1500)">
          <rect x={-88} y={-156} width={176} height={312} rx={30} fill="#1c1a2e" />
          <rect x={-78} y={-146} width={156} height={292} rx={22} fill="#271f4a" />
          <circle cx={0} cy={0} r={190} fill="url(#glow)" opacity={0.7} />
          <rect x={-78} y={-146} width={156} height={292} rx={22} fill="#d9d6fb" opacity={0.3} />
          <circle cx={0} cy={10} r={14} fill={C.orange} />
        </g>
        <rect x={380} y={1440} width={80} height={190} rx={40} fill={C.orange} transform="rotate(-30 420 1460)" />
        <rect x={620} y={1440} width={80} height={190} rx={40} fill={C.orange} transform="rotate(30 660 1460)" />
      </g>
      {/* облачко мыслей */}
      {bubble > 0 ? (
        <g transform={`translate(760 880) scale(${bubble})`} opacity={bubble}>
          <circle cx={-90} cy={110} r={10} fill={C.cream} />
          <circle cx={-60} cy={72} r={16} fill={C.cream} />
          <ellipse cx={80} cy={0} rx={230} ry={74} fill={C.cream} />
          <text x={80} y={14} fontSize={46} fontWeight={700} textAnchor="middle" fill="#5a4568" fontFamily="Comfortaa">ещё одно видео…</text>
        </g>
      ) : null}
      {/* «!!» */}
      {bang > 0 ? (
        <g transform={`translate(540 ${760 - headLift * 0.5}) scale(${bang})`}>
          <text x={0} y={0} fontSize={120} fontWeight={800} textAnchor="middle" fill={C.yellow} stroke="#c68a12" strokeWidth={5} fontFamily="Comfortaa">!!</text>
        </g>
      ) : null}
      {plane ? <PaperPlane {...plane} /> : null}
    </svg>
  );
};

export const PaperPlane: React.FC<{ readonly x: number; readonly y: number; readonly r: number; readonly o: number }> = ({ x, y, r, o }) => (
  <g transform={`translate(${x} ${y}) rotate(${r})`} opacity={o}>
    <path d="M-50 10 L60 -20 L-10 50 Z" fill="#fffaf0" />
    <path d="M-50 10 L60 -20 L-14 14 Z" fill="#e6dccb" />
    <path d="M-14 14 L-10 50 L10 22 Z" fill="#cfc4b0" />
  </g>
);

// Палец-сосиска: кончик в точке (x, y), угол в градусах от вертикали.
export const Finger: React.FC<{ readonly x: number; readonly y: number; readonly angle?: number; readonly press?: number }> = ({
  x,
  y,
  angle = -18,
  press = 0,
}) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: 0,
      height: 0,
      transform: `rotate(${angle}deg) scale(${1 - press * 0.1})`,
      transformOrigin: "0 0",
      pointerEvents: "none",
    }}
  >
    <div
      style={{
        position: "absolute",
        left: -62,
        top: -30,
        width: 124,
        height: 1200,
        borderRadius: "62px 62px 30px 30px",
        background: `linear-gradient(90deg, ${C.orange}, #f4a074 45%, ${C.orange})`,
        boxShadow: "6px 10px 0 rgba(0,0,0,0.22)",
      }}
    />
  </div>
);

export const CityNight: React.FC<{ readonly frame: number; readonly plane: { readonly x: number; readonly y: number; readonly r: number; readonly o: number } }> = ({
  frame,
  plane,
}) => {
  const stars = Array.from({ length: 46 }, (_, i) => ({
    x: (i * 337) % 1080,
    y: (i * 211) % 1100,
    s: 6 + (i % 4) * 3,
  }));
  const houses = [
    [20, 1290, 260, 420, "#3a3a8a"],
    [250, 1360, 230, 360, "#2e2e74"],
    [460, 1240, 300, 480, "#463f97"],
    [740, 1330, 330, 390, "#34347e"],
  ] as const;
  return (
    <svg viewBox="0 0 1080 1920" width="1080" height="1920" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id="nsky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#171648" />
          <stop offset="1" stopColor="#3a3283" />
        </linearGradient>
      </defs>
      <rect width="1080" height="1920" fill="url(#nsky)" />
      <circle cx={760} cy={240} r={86} fill={C.cream} />
      <circle cx={800} cy={216} r={80} fill="#1d1c53" />
      {stars.map((s, i) => (
        <rect
          key={i}
          x={s.x}
          y={s.y}
          width={s.s}
          height={s.s}
          fill={C.yellow}
          opacity={0.45 + 0.45 * Math.sin(frame / 10 + i)}
          transform={`rotate(45 ${s.x} ${s.y})`}
        />
      ))}
      {houses.map(([hx, hy, hw, hh, col], i) => (
        <g key={i}>
          <path d={`M${hx} ${hy} L${hx + hw / 2} ${hy - 110} L${hx + hw} ${hy} Z`} fill={col} />
          <rect x={hx} y={hy} width={hw} height={hh} fill={col} />
          <rect
            x={hx + hw / 2 - 40}
            y={hy + 70}
            width={80}
            height={80}
            fill={i % 2 === 0 ? C.yellow : "#5a5ab0"}
            opacity={i % 2 === 0 ? 0.95 : 0.7}
          />
          <rect x={hx + 30} y={hy + 220} width={60} height={60} fill="#5a5ab0" opacity={0.6} />
          <rect x={hx + hw - 90} y={hy + 220} width={60} height={60} fill={C.yellow} opacity={i === 2 ? 0.9 : 0.4} />
        </g>
      ))}
      {/* кот на крыше */}
      <path d="M598 1118 q10 -36 30 0 q10 30 -30 0Z" fill="#14133d" />
      <PaperPlane {...plane} />
      <rect x={0} y={1790} width={1080} height={130} fill="#1f4f48" />
      {Array.from({ length: 8 }).map((_, i) => (
        <circle key={i} cx={i * 150 + 40} cy={1800} r={70} fill="#2d6d5f" />
      ))}
    </svg>
  );
};
