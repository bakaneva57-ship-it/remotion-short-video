import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  Loop,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { buildTiming, INK, SANS, SCENES, VoiceData } from "./HowToDyn";

// Формат «Смонтировал Claude» из референса «тутор монтаж»: заголовок, большая карточка (вставка сверху,
// говорящий снизу, субтитры плашкой на стыке) и маленькая карточка слева; карточки «До» и «После»
// меняются местами. Геометрия снята с референса (464x824) и пересчитана на 1080x1920 (x2,3276).

const ORANGE = "#e0654f";
const BIG = { x: 319, y: 472, w: 638, h: 1134 };
const SMALL = { x: 67, y: 857, w: 221, h: 396 };
const SWAP = 14;
const ORIG_FRAMES = 414; // исходник «в шлеме» 13,8 с

const ease = Easing.bezier(0.5, 0, 0.2, 1);
const lerp = (a: number, b: number, t: number): number => a + (b - a) * t;

type Toggle = { f: number; after: boolean };

// Каждая карточка: геометрия по p (1 = большая)
const geo = (p: number) => ({
  x: lerp(SMALL.x, BIG.x, p),
  y: lerp(SMALL.y, BIG.y, p),
  w: lerp(SMALL.w, BIG.w, p),
  h: lerp(SMALL.h, BIG.h, p),
});

const Star: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth="2.2" strokeLinecap="round">
    {[0, 45, 90, 135].map((a) => (
      <path key={a} d="M12 4.2v15.6" transform={`rotate(${a} 12 12)`} />
    ))}
  </svg>
);

const Header: React.FC = () => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, 14], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", top: 292, left: 0, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 20, opacity: p, transform: `translateY(${(1 - p) * -30}px)` }}>
      <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 78, color: "#15151a", letterSpacing: "-0.02em" }}>Смонтировал</span>
      <span style={{ width: 84, height: 84, borderRadius: 22, background: ORANGE, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Star size={58} />
      </span>
      <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 78, color: ORANGE, letterSpacing: "-0.02em" }}>Claude</span>
    </div>
  );
};

const Pill: React.FC<{ text: string; after: boolean; p: number; w: number }> = ({ text, after, p, w }) => {
  const k = lerp(0.62, 1, p);
  return (
    <div
      style={{
        position: "absolute",
        left: w / 2,
        top: -28 * k,
        transform: "translateX(-50%)",
        padding: `${6 * k}px ${26 * k}px`,
        borderRadius: 40,
        background: after ? ORANGE : "#fff",
        color: after ? "#fff" : "#15151a",
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: 31 * k,
        boxShadow: "0 6px 16px rgba(0,0,0,.15)",
        whiteSpace: "nowrap",
      }}
    >
      {text}
    </div>
  );
};

const Speaker: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <div style={{ width: w, height: h, overflow: "hidden", position: "relative", background: "#222" }}>
    <Loop durationInFrames={ORIG_FRAMES}>
      <OffthreadVideo src={staticFile("primer-shlem.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "30% 50%" }} />
    </Loop>
  </div>
);

const SubPill: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 0, width: BIG.w, top: BIG.h / 2 - 34, display: "flex", justifyContent: "center", zIndex: 5 }}>
    <div style={{ padding: "6px 22px", borderRadius: 16, background: "rgba(8,8,10,.78)", color: "#fff", fontFamily: SANS, fontWeight: 700, fontSize: 40, letterSpacing: "-0.01em", whiteSpace: "nowrap" }}>{text}</div>
  </div>
);

const InstagramIcon: React.FC = () => (
  <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#d6336c" strokeWidth="2">
    <rect x="3" y="3" width="18" height="18" rx="5" />
    <circle cx="12" cy="12" r="4" />
    <circle cx="17.5" cy="6.5" r="1" fill="#d6336c" />
  </svg>
);

export const TutorFormat: React.FC<{ voice: VoiceData; wav: string }> = ({ voice, wav }) => {
  const frame = useCurrentFrame();
  const { starts, ends, chunks } = React.useMemo(() => buildTiming(voice), [voice]);
  const total = voice.frames;

  // «До» выходит на большой экран три раза
  const toggles: Toggle[] = React.useMemo(
    () => [
      { f: 0, after: true },
      { f: Math.round(total * 0.22), after: false },
      { f: Math.round(total * 0.3), after: true },
      { f: Math.round(total * 0.57), after: false },
      { f: Math.round(total * 0.64), after: true },
      { f: Math.round(total * 0.84), after: false },
      { f: Math.round(total * 0.9), after: true },
    ],
    [total]
  );
  let idx = 0;
  toggles.forEach((t, i) => {
    if (frame >= t.f) idx = i;
  });
  const cur = toggles[idx];
  const prev = toggles[Math.max(0, idx - 1)];
  const tt = ease(Math.min(1, Math.max(0, (frame - cur.f) / SWAP)));
  const pAfter = idx === 0 ? 1 : lerp(prev.after ? 1 : 0, cur.after ? 1 : 0, tt);
  const swing = idx === 0 ? 0 : Math.sin(Math.PI * tt);
  const intro = interpolate(frame, [4, 22], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });

  const gA = geo(pAfter);
  const gB = geo(1 - pAfter);
  const chunk = chunks.find((c) => frame >= c.from && frame < c.to);
  const small = pAfter >= 0.5 ? gB : gA;

  const card = (g: ReturnType<typeof geo>, p: number, z: number, tilt: number, children: React.ReactNode, after: boolean): React.ReactNode => {
    const s = g.w / BIG.w;
    return (
      <div style={{ position: "absolute", left: g.x, top: g.y, width: g.w, height: g.h, zIndex: z, transform: `rotate(${tilt}deg) translateY(${(1 - intro) * 60}px)`, opacity: intro }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: lerp(24, 34, p), overflow: "hidden", background: "#111", boxShadow: "0 24px 54px rgba(0,0,0,.2)" }}>
          <div style={{ width: BIG.w, height: BIG.h, transform: `scale(${s})`, transformOrigin: "0 0", position: "relative" }}>{children}</div>
        </div>
        <Pill text={after ? "После" : "До"} after={after} p={p} w={g.w} />
      </div>
    );
  };

  const afterContent = (
    <>
      <div style={{ position: "absolute", left: 0, top: 0, width: BIG.w, height: BIG.h / 2, overflow: "hidden", background: "#f4f0e8" }}>
        {SCENES.map((S, i) => (
          <Sequence key={i} from={starts[i]} durationInFrames={ends[i] - starts[i]}>
            <div style={{ position: "absolute", left: 16.6, top: -118, width: 1080, height: 1920, transform: "scale(0.56)", transformOrigin: "0 0" }}>
              <S d={ends[i] - starts[i]} />
            </div>
          </Sequence>
        ))}
      </div>
      <div style={{ position: "absolute", left: 0, top: BIG.h / 2, width: BIG.w, height: BIG.h / 2 }}>
        <Speaker w={BIG.w} h={BIG.h / 2} />
      </div>
      {chunk ? <SubPill text={chunk.words.map((w) => w.t.replace(/[.,:?!«»]/g, "").toLowerCase()).join(" ")} /> : null}
    </>
  );
  const beforeContent = <Speaker w={BIG.w} h={BIG.h} />;

  return (
    <AbsoluteFill style={{ background: "radial-gradient(900px 1200px at 50% 40%, #f1efeb, #e3e0da)" }}>
      <Header />
      {card(gA, pAfter, pAfter >= 0.5 ? 3 : 2, swing * (pAfter >= 0.5 ? -4 : 4), afterContent, true)}
      {card(gB, 1 - pAfter, pAfter >= 0.5 ? 2 : 3, swing * (pAfter >= 0.5 ? 4 : -4), beforeContent, false)}
      <div style={{ position: "absolute", left: small.x, width: small.w, top: small.y + small.h + 26, display: "flex", justifyContent: "center", alignItems: "center", gap: 10, opacity: intro, fontFamily: SANS, fontWeight: 500, fontSize: 31, color: "#2a2a30" }}>
        <InstagramIcon />
        dadaria_ai
      </div>
      <Audio src={staticFile(wav)} volume={1} />
      <Audio src={staticFile("assets/music/uplifting-bass.mp3")} volume={0.06} />
      {toggles.slice(1).map((t, i) => (
        <Sequence key={i} from={t.f}>
          <Audio src={staticFile("assets/sfx/swish.wav")} volume={0.22} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};

export const TUTOR_INK = INK;
