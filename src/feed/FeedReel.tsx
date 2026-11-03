import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Comfortaa";
import { Bedroom, C, CityNight, Finger } from "./art";

// Ролик «лента в 3:07»: повтор механики мультика «Claude's For You page» (бумажная спальня → наезд в телефон →
// лента с короткими клипами, лайк и свайп пальцем → рекурсия → сообщение → утро, самолётик).
// Вместо мультяшных клипов внутри ленты идут реальные вставки Влада (public/feed/c1..c7.mp4).
const { fontFamily } = loadFont("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] });

export const FEED_FPS = 30;
const SW = 12; // длина свайпа
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ease = Easing.bezier(0.3, 0.0, 0.2, 1);

type Item = {
  readonly src: string;
  readonly step: number; // сколько кадров клип лежит на месте
  readonly clock: string;
  readonly volume: number;
  readonly handle: string;
  readonly caption: string;
  readonly music: string;
  readonly likes: string;
  readonly comments: string;
  readonly plate: string;
  readonly sticker: string;
  readonly stickerAt: readonly [number, number, number]; // x, y, угол
  readonly stickerColor: string;
};

const ITEMS: readonly Item[] = [
  { src: "feed/c1.mp4", step: 132, clock: "3:07", volume: 0.55, handle: "@moto.vietnam", caption: "утро на байке вдоль моря #дананг #вайб", music: "звук мотора · оригинальный звук", likes: "48.2K", comments: "1,024", plate: "так, ещё одно видео и сплю", sticker: "вжжжж!", stickerAt: [330, 560, -7], stickerColor: "#f6c944" },
  { src: "feed/c2.mp4", step: 132, clock: "3:12", volume: 0.55, handle: "@gory.i.more", caption: "дорога в горы, ветер в лицо #вьетнам", music: "ветер · оригинальный звук", likes: "92.7K", comments: "2,310", plate: "стоп, это же Вьетнам?", sticker: "ого, горы!", stickerAt: [540, 520, 6], stickerColor: "#7fd6a8" },
  { src: "feed/c3.mp4", step: 132, clock: "3:26", volume: 1, handle: "@zakat.hunter", caption: "закат над долиной, канатка вдали #тишина", music: "тихий вечер · оригинальный звук", likes: "130K", comments: "3,987", plate: "красота какая…", sticker: "тихо…", stickerAt: [500, 600, -5], stickerColor: "#f4a3c0" },
  { src: "feed/c4.mp4", step: 132, clock: "3:48", volume: 0.5, handle: "@foam.party.vn", caption: "пенная вечеринка на пляже #пена #лето", music: "пляжный бит · оригинальный звук", likes: "211K", comments: "5,412", plate: "в пене по пояс 😳", sticker: "ПЕНА!", stickerAt: [540, 500, 8], stickerColor: "#8fd3ff" },
  { src: "feed/c5.mp4", step: 117, clock: "4:13", volume: 0.45, handle: "@night.danang", caption: "ночной Дананг, неон не спит #localchili", music: "ночной город · оригинальный звук", likes: "77.3K", comments: "1,876", plate: "ночью тут ещё лучше", sticker: "ночь ожила", stickerAt: [540, 640, -6], stickerColor: "#ff9a6b" },
  { src: "feed/c6.mp4", step: 132, clock: "4:52", volume: 0.45, handle: "@bike.at.night", caption: "чёрный зверь у бара #мото #ночь", music: "бас · оригинальный звук", likes: "63.9K", comments: "980", plate: "хочу такой же", sticker: "огонь!", stickerAt: [540, 560, 7], stickerColor: "#ff6b8b" },
  { src: "feed/c7.mp4", step: 132, clock: "5:30", volume: 0.85, handle: "@druzya.na.terrase", caption: "вечер на террасе с ноутбуком и коктейлями #комьюнити", music: "разговоры · оригинальный звук", likes: "154K", comments: "4,205", plate: "а вот и компания", sticker: "свои!", stickerAt: [540, 520, -5], stickerColor: "#f6c944" },
];

const FEED0 = 176; // кадр, где первый клип лёг на место
const STARTS: number[] = [];
{
  let t = FEED0;
  ITEMS.forEach((it) => {
    STARTS.push(t);
    t += it.step + SW;
  });
}
const D_START = STARTS[STARTS.length - 1] + ITEMS[ITEMS.length - 1].step + SW; // рекурсия
const D_LEN = 126;
const E_START = D_START + D_LEN;
const E_LEN = 96;
const F_START = E_START + E_LEN;
const F_LEN = 96;
export const FEED_FRAMES = F_START + F_LEN;

const HeartIcon: React.FC<{ readonly size: number; readonly fill: string }> = ({ size, fill }) => (
  <svg width={size} height={size} viewBox="0 0 24 24">
    <path d="M12 21s-7.5-4.6-9.6-9.2C.8 8.3 3 4.5 6.7 4.5c2 0 3.6 1.1 5.3 3 1.7-1.9 3.3-3 5.3-3 3.7 0 5.9 3.8 4.3 7.3C19.5 16.4 12 21 12 21z" fill={fill} stroke="#fff" strokeWidth={0} />
  </svg>
);

const RailBtn: React.FC<{ readonly y: number; readonly label: string; readonly children: React.ReactNode }> = ({ y, label, children }) => (
  <div style={{ position: "absolute", left: 930, width: 100, top: y - 50, textAlign: "center", color: "#fff", fontFamily, fontWeight: 700, fontSize: 28, textShadow: "0 2px 6px rgba(0,0,0,0.5)" }}>
    <div style={{ height: 76, display: "flex", justifyContent: "center", alignItems: "center" }}>{children}</div>
    <div style={{ marginTop: 4 }}>{label}</div>
  </div>
);

// Интерфейс ленты поверх «видео». liked: 0..1 (сердце закрашено), lf: локальный кадр элемента.
const FeedChrome: React.FC<{
  readonly clock: string;
  readonly handle: string;
  readonly caption: string;
  readonly music: string;
  readonly likes: string;
  readonly comments: string;
  readonly liked: boolean;
  readonly children: React.ReactNode;
}> = ({ clock, handle, caption, music, likes, comments, liked, children }) => (
  <AbsoluteFill style={{ background: "#000", fontFamily }}>
    {children}
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 300, background: "linear-gradient(rgba(0,0,0,0.5), rgba(0,0,0,0))" }} />
    <div style={{ position: "absolute", left: 0, right: 0, top: 1380, bottom: 0, background: "linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.62))" }} />
    <div style={{ position: "absolute", left: 62, top: 36, color: "#fff", fontWeight: 700, fontSize: 40 }}>{clock}</div>
    <div style={{ position: "absolute", right: 60, top: 44, display: "flex", gap: 14, alignItems: "center" }}>
      <div style={{ display: "flex", gap: 4, alignItems: "flex-end" }}>
        {[14, 22, 30, 38].map((h) => (
          <div key={h} style={{ width: 8, height: h, background: "#fff", borderRadius: 2 }} />
        ))}
      </div>
      <div style={{ width: 62, height: 30, border: "3px solid #fff", borderRadius: 9, position: "relative" }}>
        <div style={{ position: "absolute", left: 4, top: 4, width: 18, height: 16, background: "#fff", borderRadius: 3 }} />
      </div>
    </div>
    <div style={{ position: "absolute", top: 118, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 64, color: "#fff", fontSize: 40, fontWeight: 700, textShadow: "0 2px 8px rgba(0,0,0,0.5)" }}>
      <span style={{ opacity: 0.65 }}>Following</span>
      <span style={{ borderBottom: "5px solid #fff", paddingBottom: 6 }}>For You</span>
    </div>
    <svg style={{ position: "absolute", right: 56, top: 112 }} width={56} height={56} viewBox="0 0 24 24" fill="none" stroke="#fff" strokeWidth={2.4} strokeLinecap="round">
      <circle cx={10.5} cy={10.5} r={6.5} />
      <path d="M15.5 15.5 L21 21" />
    </svg>
    {/* правая колонка */}
    <div style={{ position: "absolute", left: 928, top: 960, width: 104, height: 104 }}>
      <div style={{ width: 104, height: 104, borderRadius: 52, background: C.cream, border: "6px solid #fff", display: "flex", alignItems: "center", justifyContent: "center", color: "#d46f3f", fontSize: 54, fontWeight: 700 }}>✺</div>
      <div style={{ position: "absolute", left: 34, top: 82, width: 36, height: 36, borderRadius: 18, background: "#fe2c55", color: "#fff", textAlign: "center", fontSize: 30, lineHeight: "34px", fontWeight: 700 }}>+</div>
    </div>
    <RailBtn y={1180} label={likes}><HeartIcon size={78} fill={liked ? "#fe2c55" : "#fff"} /></RailBtn>
    <RailBtn y={1330} label={comments}>
      <svg width={74} height={74} viewBox="0 0 24 24"><path d="M12 3C6.8 3 3 6.5 3 11c0 2.3 1 4.3 2.7 5.8L5 21l4.2-2c.9.2 1.8.3 2.800.3 5.2 0 9-3.500 9-8.300S17.200 3 12 3z" fill="#fff" /><circle cx={8} cy={11} r={1.300} fill="#555" /><circle cx={12} cy={11} r={1.300} fill="#555" /><circle cx={16} cy={11} r={1.300} fill="#555" /></svg>
    </RailBtn>
    <RailBtn y={1480} label="3,301">
      <svg width={70} height={70} viewBox="0 0 24 24"><path d="M6 3h12v18l-6-4.500L6 21z" fill="#fff" /></svg>
    </RailBtn>
    <RailBtn y={1630} label="2,048">
      <svg width={74} height={74} viewBox="0 0 24 24"><path d="M14 4l8 7-8 7v-4.500C8.500 13.500 5 15 3 19c.5-6 4-10 11-10.500z" fill="#fff" /></svg>
    </RailBtn>
    <div style={{ position: "absolute", left: 940, top: 1700, width: 84, height: 84, borderRadius: 42, background: "#222", border: "10px solid #333", boxSizing: "border-box" }}>
      <div style={{ margin: 14, width: 24, height: 24, borderRadius: 12, background: "#7fd6a8" }} />
    </div>
    {/* подпись */}
    <div style={{ position: "absolute", left: 44, top: 1558, width: 840, color: "#fff", textShadow: "0 2px 6px rgba(0,0,0,0.6)" }}>
      <div style={{ fontSize: 38, fontWeight: 700 }}>{handle}</div>
      <div style={{ fontSize: 30, fontWeight: 500, marginTop: 8, lineHeight: 1.25 }}>{caption}</div>
      <div style={{ fontSize: 28, fontWeight: 500, marginTop: 16, opacity: 0.9 }}>♫ {music}</div>
    </div>
    {/* нижнее меню */}
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 128, background: "#0b0b0b", display: "flex", justifyContent: "space-around", alignItems: "center", color: "#fff", fontSize: 24, fontWeight: 700, paddingBottom: 14 }}>
      {["Home", "Friends", "", "Inbox", "Profile"].map((l, i) =>
        l === "" ? (
          <div key={i} style={{ width: 88, height: 58, borderRadius: 16, background: "#fff", color: "#111", fontSize: 44, textAlign: "center", lineHeight: "56px", boxShadow: "-5px 0 0 #25f4ee, 5px 0 0 #fe2c55" }}>+</div>
        ) : (
          <div key={i} style={{ textAlign: "center", opacity: i === 0 ? 1 : 0.6 }}>
            <div style={{ width: 38, height: 38, margin: "0 auto 4px", borderRadius: i === 0 ? 8 : 19, background: "#fff", opacity: 0.9 }} />
            {l}
          </div>
        ),
      )}
    </div>
  </AbsoluteFill>
);

const HeartBurst: React.FC<{ readonly lf: number }> = ({ lf }) => {
  if (lf < 0 || lf > 30) return null;
  return (
    <>
      {Array.from({ length: 8 }).map((_, i) => {
        const a = (i / 8) * Math.PI * 2;
        const d = interpolate(lf, [0, 30], [0, 150 + (i % 3) * 40], { ...clamp, easing: Easing.out(Easing.cubic) });
        return (
          <div key={i} style={{ position: "absolute", left: 984 + Math.cos(a) * d - 20, top: 1180 + Math.sin(a) * d - 20, opacity: interpolate(lf, [10, 30], [1, 0], clamp) }}>
            <HeartIcon size={40} fill={i % 2 ? "#ff7a9c" : "#fe2c55"} />
          </div>
        );
      })}
    </>
  );
};

const Sticker: React.FC<{ readonly lf: number; readonly item: Item }> = ({ lf, item }) => {
  const { fps } = useVideoConfig();
  const at = 34;
  const s = spring({ frame: lf - at, fps, config: { damping: 9, stiffness: 150 } });
  const out = interpolate(lf, [item.step - 40, item.step - 28], [1, 0], clamp);
  if (lf < at) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: item.stickerAt[0],
        top: item.stickerAt[1],
        transform: `translate(-50%, -50%) rotate(${item.stickerAt[2]}deg) scale(${s * out})`,
        fontFamily,
        fontWeight: 700,
        fontSize: 112,
        color: item.stickerColor,
        WebkitTextStroke: "22px #fffaf0",
        paintOrder: "stroke fill",
        whiteSpace: "nowrap",
        filter: "drop-shadow(0 8px 0 rgba(0,0,0,0.25))",
      }}
    >
      {item.sticker}
    </div>
  );
};

const Plate: React.FC<{ readonly lf: number; readonly text: string; readonly step: number }> = ({ lf, text, step }) => {
  const { fps } = useVideoConfig();
  const at = 58;
  const s = spring({ frame: lf - at, fps, config: { damping: 14, stiffness: 140 } });
  const out = interpolate(lf, [step - 52, step - 40], [1, 0], clamp);
  if (lf < at) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: 44,
        top: 1442,
        transform: `scale(${s * out})`,
        transformOrigin: "0 50%",
        background: C.cream,
        borderRadius: 40,
        padding: "16px 30px 16px 26px",
        fontFamily,
        fontWeight: 700,
        fontSize: 40,
        color: "#5a4568",
        display: "flex",
        gap: 14,
        alignItems: "center",
        boxShadow: "0 6px 0 rgba(0,0,0,0.25)",
      }}
    >
      <span style={{ color: C.orange, fontSize: 46 }}>✺</span>
      {text}
    </div>
  );
};

// Палец: лайк в конце клипа, потом свайп вверх.
const FeedFinger: React.FC<{ readonly lf: number; readonly step: number }> = ({ lf, step }) => {
  const tap = step - 62;
  const likeP = interpolate(lf, [tap - 22, tap, tap + 20], [0, 1, 0], clamp);
  const x1 = interpolate(likeP, [0, 1], [1260, 984]);
  const y1 = interpolate(likeP, [0, 1], [2200, 1198]);
  const press = lf >= tap && lf < tap + 8 ? 1 : 0;
  const swP = interpolate(lf, [step - 12, step], [0, 1], { ...clamp, easing: Easing.out(Easing.quad) });
  const swUp = interpolate(lf, [step, step + SW + 4], [0, 1], { ...clamp, easing: ease });
  const swipeY = 2250 - 450 * swP - 1100 * swUp;
  return (
    <>
      {lf > tap - 24 && lf < tap + 22 ? <Finger x={x1} y={y1} angle={-22} press={press} /> : null}
      {lf > step - 14 && lf < step + SW + 6 ? <Finger x={640} y={swipeY} angle={-6} /> : null}
    </>
  );
};

// Рекурсия: телефон в телефоне, камера бесконечно ныряет вглубь.
const Level: React.FC<{ readonly depth: number }> = ({ depth }) => (
  <div style={{ position: "absolute", inset: 0, background: depth % 2 ? "#242366" : "#1b1a4f", borderRadius: depth ? 60 : 0, border: depth ? "12px solid #0d0c24" : "none", boxSizing: "border-box" }}>
    <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: "14%", background: "linear-gradient(rgba(0,0,0,0.4), transparent)" }} />
    <div style={{ position: "absolute", right: "4%", top: "56%", display: "flex", flexDirection: "column", gap: "3%" }}>
      {[0, 1, 2, 3].map((i) => (
        <div key={i} style={{ width: 54 * 0.8 ** depth, height: 54 * 0.8 ** depth, borderRadius: "50%", background: i === 1 ? "#fe2c55" : "#fff", opacity: 0.85 }} />
      ))}
    </div>
    <div style={{ position: "absolute", left: "-6%", bottom: "-4%", width: "22%", height: "46%", borderRadius: 999, background: C.orange, transform: "rotate(18deg)" }} />
    <div style={{ position: "absolute", right: "-6%", bottom: "-4%", width: "22%", height: "46%", borderRadius: 999, background: C.orange, transform: "rotate(-18deg)" }} />
    <div style={{ position: "absolute", left: "10%", top: "10%", width: "80%", height: "80%" }}>
      {depth < 11 ? <Level depth={depth + 1} /> : null}
    </div>
  </div>
);

const Tunnel: React.FC<{ readonly lf: number }> = ({ lf }) => {
  const p = (lf / 70) % 1;
  const s = 1.25 ** p;
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#12113a" }}>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${s})`, transformOrigin: "50% 50%" }}>
        <div style={{ position: "absolute", left: "12%", top: "12%", width: "76%", height: "76%" }}>
          <Level depth={1} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Notice: React.FC<{ readonly lf: number }> = ({ lf }) => {
  const { fps } = useVideoConfig();
  const s = spring({ frame: lf, fps, config: { damping: 14, stiffness: 120 } });
  const y = interpolate(s, [0, 1], [-260, 190]);
  if (lf < 0) return null;
  return (
    <div style={{ position: "absolute", left: 40, right: 40, top: y, background: "rgba(250,246,238,0.96)", borderRadius: 44, padding: "28px 34px", fontFamily, color: "#2a2433", boxShadow: "0 18px 40px rgba(0,0,0,0.4)" }}>
      <div style={{ fontSize: 26, fontWeight: 700, color: "#7d7590", letterSpacing: 2 }}>СООБЩЕНИЯ · сейчас</div>
      <div style={{ fontSize: 44, fontWeight: 700, marginTop: 8 }}>Влад</div>
      <div style={{ fontSize: 42, fontWeight: 500, marginTop: 4, lineHeight: 1.25 }}>ты не спишь? собирай рюкзак, летим во Вьетнам ✈️</div>
    </div>
  );
};

const Paper: React.FC<{ readonly o?: number }> = ({ o = 0.16 }) => (
  <AbsoluteFill style={{ backgroundImage: `url(${staticFile("feed/noise.png")})`, backgroundSize: "256px", mixBlendMode: "overlay", opacity: o, pointerEvents: "none" }} />
);

const LockScreen: React.FC<{ readonly lf: number }> = ({ lf }) => {
  const up = interpolate(lf, [0, 16], [0, -1920], { ...clamp, easing: ease });
  const fade = interpolate(lf, [-10, -2], [0, 1], clamp);
  if (lf > 18 || lf < -10) return null;
  return (
    <AbsoluteFill style={{ transform: `translateY(${up}px)`, opacity: fade, background: "linear-gradient(#2a2160, #4a3a93)", fontFamily, color: "#fff", alignItems: "center" }}>
      <div style={{ marginTop: 250, fontSize: 200, fontWeight: 700 }}>3:07</div>
      <div style={{ fontSize: 46, fontWeight: 500, opacity: 0.85 }}>вторник, 3 сентября</div>
      <div style={{ position: "absolute", bottom: 90, width: 300, height: 10, borderRadius: 5, background: "#fff", opacity: 0.8 }} />
    </AbsoluteFill>
  );
};

const FeedItem: React.FC<{ readonly item: Item; readonly index: number }> = ({ item, index }) => {
  const frame = useCurrentFrame(); // кадр от начала Sequence = s_i - SW
  const lf = frame - SW;
  const dur = item.step + 2 * SW;
  const tapF = item.step - 62;
  const liked = lf >= tapF + 2;
  const inY = index === 0 ? 0 : interpolate(frame, [0, SW], [1920, 0], { ...clamp, easing: ease });
  const outY = interpolate(lf, [item.step, item.step + SW], [0, -1920], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ transform: `translateY(${inY + outY}px)` }}>
      <FeedChrome clock={item.clock} handle={item.handle} caption={item.caption} music={item.music} likes={item.likes} comments={item.comments} liked={liked}>
        <OffthreadVideo
          src={staticFile(item.src)}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }}
          volume={(f) => item.volume * interpolate(f, [0, 12, dur - 12, dur], [0, 1, 1, 0], clamp)}
        />
        <Sticker lf={lf} item={item} />
        <Plate lf={lf} text={item.plate} step={item.step} />
        <HeartBurst lf={lf - tapF - 2} />
      </FeedChrome>
      <FeedFinger lf={lf} step={item.step} />
    </AbsoluteFill>
  );
};

const Sparks: React.FC<{ readonly lf: number }> = ({ lf }) => {
  if (lf < 0 || lf > 40) return null;
  return (
    <svg viewBox="0 0 1080 1920" style={{ position: "absolute", inset: 0 }}>
      {Array.from({ length: 16 }).map((_, i) => {
        const a = (i / 16) * Math.PI * 2 + 0.3;
        const d = interpolate(lf, [0, 40], [40, 260 + (i % 4) * 50], { ...clamp, easing: Easing.out(Easing.cubic) });
        return (
          <rect key={i} x={540 + Math.cos(a) * d} y={1010 + Math.sin(a) * d} width={22} height={22} fill={i % 3 ? C.yellow : "#ff9a6b"} opacity={interpolate(lf, [20, 40], [1, 0], clamp)} transform={`rotate(${lf * 9} ${540 + Math.cos(a) * d} ${1010 + Math.sin(a) * d})`} />
        );
      })}
    </svg>
  );
};

export const FeedReel: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // A: спальня + наезд в телефон
  const zoomP = interpolate(frame, [88, 166], [0, 1], { ...clamp, easing: Easing.bezier(0.6, 0, 0.3, 1) });
  const scale = 1 + 0.04 * interpolate(frame, [0, 88], [0, 1], clamp) + 5.1 * zoomP;
  const ty = (960 - 1500) * zoomP;
  const bubble = spring({ frame: frame - 52, fps, config: { damping: 11, stiffness: 120 } });
  const introText = interpolate(frame, [0, 10, 62, 76], [0, 1, 1, 0], clamp);

  // E: утро
  const el = frame - E_START;
  const jump = spring({ frame: el - 4, fps, config: { damping: 8, stiffness: 160 } });
  const bang = spring({ frame: el - 8, fps, config: { damping: 8, stiffness: 140 } });
  const planeU = interpolate(el, [34, 92], [0, 1], { ...clamp, easing: Easing.in(Easing.quad) });
  const ePlane = el > 34 ? { x: 540 + 150 * planeU, y: 1450 - 930 * planeU, r: -48 - 10 * planeU, o: 1 - interpolate(el, [80, 94], [0, 1], clamp) } : undefined;

  // F: ночной город, самолётик
  const fl = frame - F_START;
  const u = interpolate(fl, [0, F_LEN - 10], [0, 1], clamp);
  const fx = -80 + 1240 * u;
  const fy = 1050 - 420 * u + 90 * Math.sin(u * Math.PI * 4);
  const fr = -22 + 35 * Math.cos(u * Math.PI * 4);
  const fOut = interpolate(fl, [F_LEN - 24, F_LEN], [1, 0], clamp);

  const dl = frame - D_START;
  const tunnelItem = (
    <FeedChrome clock="5:58" handle="@you" caption="pov: ты листаешь ленту в 3 ночи #рекурсия" music="тишина · оригинальный звук" likes="∞" comments="∞" liked>
      <Tunnel lf={dl} />
      <Notice lf={dl - 56} />
    </FeedChrome>
  );
  const dIn = interpolate(dl, [-SW, 0], [1920, 0], { ...clamp, easing: ease });

  return (
    <AbsoluteFill style={{ background: "#12113a" }}>
      {/* A */}
      {frame < 190 ? (
        <AbsoluteFill style={{ opacity: interpolate(frame, [158, 170], [1, 0], clamp) }}>
          <AbsoluteFill style={{ transform: `translateY(${ty}px) scale(${scale})`, transformOrigin: "540px 1500px" }}>
            <Bedroom frame={frame} clock="3:07" bubble={Math.max(0, bubble)} />
          </AbsoluteFill>
          <div style={{ position: "absolute", top: 24, left: 0, right: 0, textAlign: "center", opacity: introText * (1 - zoomP), color: C.cream, fontFamily, fontWeight: 700 }}>
            <div style={{ fontSize: 76 }}>3:07 am</div>
            <div style={{ fontSize: 40, fontWeight: 500, opacity: 0.8 }}>новых сообщений нет…</div>
          </div>
          <Paper />
        </AbsoluteFill>
      ) : null}

      {/* лента */}
      {ITEMS.map((it, i) => (
        <Sequence key={it.src} from={STARTS[i] - SW} durationInFrames={it.step + 2 * SW} layout="none">
          <FeedItem item={it} index={i} />
        </Sequence>
      ))}
      <LockScreen lf={frame - (STARTS[0] - SW + 2)} />

      {/* D: рекурсия */}
      <Sequence from={D_START - SW} durationInFrames={D_LEN + SW + 10} layout="none">
        <AbsoluteFill style={{ transform: `translateY(${dIn}px)`, opacity: interpolate(frame, [E_START, E_START + 6], [1, 0], clamp) }}>
          {tunnelItem}
          {dl < 8 ? <Finger x={640} y={interpolate(dl, [-SW - 8, -SW + 4, 0, 6], [2250, 1700, 700, -400], clamp)} angle={-6} /> : null}
        </AbsoluteFill>
      </Sequence>

      {/* E: утро */}
      {frame >= E_START - 2 && frame < F_START + 8 ? (
        <AbsoluteFill style={{ opacity: interpolate(frame, [E_START - 2, E_START + 4, F_START, F_START + 8], [0, 1, 1, 0], clamp) }}>
          <Bedroom frame={frame} clock="5:58" mood={el > 3 ? "shock" : "sleepy"} headLift={90 * jump} bang={Math.max(0, bang)} plane={ePlane} />
          <Sparks lf={el - 6} />
          <Paper />
        </AbsoluteFill>
      ) : null}

      {/* F: город */}
      {frame >= F_START - 2 ? (
        <AbsoluteFill style={{ opacity: interpolate(frame, [F_START - 2, F_START + 8], [0, 1], clamp) * fOut }}>
          <CityNight frame={frame} plane={{ x: fx, y: fy, r: fr, o: 1 }} />
          <Paper />
        </AbsoluteFill>
      ) : null}

      {/* звук: комната, зум, свайпы, лайки, сообщение */}
      <Sequence from={0} durationInFrames={176}>
        <Audio src={staticFile("feed/room.wav")} volume={(f) => 0.5 * interpolate(f, [0, 10, 150, 175], [0, 1, 1, 0], clamp)} />
      </Sequence>
      <Sequence from={E_START} durationInFrames={E_LEN + F_LEN}>
        <Audio src={staticFile("feed/room.wav")} volume={(f) => 0.5 * interpolate(f, [0, 10, E_LEN + F_LEN - 40, E_LEN + F_LEN], [0, 1, 1, 0], clamp)} />
      </Sequence>
      <Sequence from={96}><Audio src={staticFile("assets/sfx/zoom.mp3")} volume={0.22} /></Sequence>
      {[...STARTS.slice(1), D_START].map((s) => (
        <Sequence key={`w${s}`} from={s - SW} durationInFrames={30}><Audio src={staticFile("assets/sfx/whoosh.mp3")} volume={0.2} /></Sequence>
      ))}
      {ITEMS.map((it, i) => (
        <Sequence key={`l${i}`} from={STARTS[i] + it.step - 60} durationInFrames={40}><Audio src={staticFile("assets/sfx/glass-pop.mp3")} volume={0.25} /></Sequence>
      ))}
      <Sequence from={D_START + 56} durationInFrames={50}><Audio src={staticFile("feed/ding.wav")} volume={0.5} /></Sequence>
      <Sequence from={E_START + 6} durationInFrames={30}><Audio src={staticFile("assets/sfx/alert-pop.mp3")} volume={0.22} /></Sequence>
      <Sequence from={E_START + 36} durationInFrames={40}><Audio src={staticFile("assets/sfx/swish.wav")} volume={0.3} /></Sequence>
    </AbsoluteFill>
  );
};
