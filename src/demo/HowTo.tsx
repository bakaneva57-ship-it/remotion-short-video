import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
import { loadFont as loadPlayfair } from "@remotion/google-fonts/PlayfairDisplay";
import React from "react";
import {
  AbsoluteFill,
  Audio,
  Easing,
  interpolate,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import voice from "../data/howto-voice.json";

// Инструкция «как сделать такой монтаж с Claude». Структура взята у референса «Пример»
// (хук, пять шагов с макетом экрана и курсором, итог, доказательство, призыв), стиль наш (синее стекло, золото).

const FPS = 30;
export const HOWTO_FRAMES = 1372;

const { fontFamily: SERIF } = loadPlayfair("normal", { weights: ["700"], subsets: ["cyrillic", "latin"] });
const { fontFamily: SANS } = loadOnest("normal", { weights: ["500", "700", "900"], subsets: ["cyrillic", "latin"] });

const E = Easing.bezier(0.16, 1, 0.3, 1);
const prog = (f: number, a: number, b: number): number =>
  interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: E });
const lin = (f: number, a: number, b: number): number =>
  interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

// ---------- Сцены и тайминги ----------
const LINES = voice.lines;
const sec = (v: number): number => Math.round(v * FPS);
const SCENE_START = LINES.map((l, i) => (i === 0 ? 0 : sec(l.start - 0.15)));
const SCENE_END = SCENE_START.map((_, i) => SCENE_START[i + 1] ?? HOWTO_FRAMES);

const DISPLAY = [
  "Монтаж за тебя. Из сырого видео получается готовый ролик, и вот как это сделать с Claude.",
  "Шаг первый. Положи видео в iCloud Drive. В чат больше 30 МБ не отправить, поэтому просто напиши Claude название файла.",
  "Шаг второй. Claude переводит видео в нужный формат и расшифровывает речь с точными таймкодами каждого слова.",
  "Шаг третий. Он вырезает запинки и паузы и склеивает всё в один плавный файл.",
  "Шаг четвёртый. Добавляет субтитры, стеклянные плашки и мягкие звуки.",
  "Шаг пятый. Собирает до и после: сверху монтаж, снизу оригинал, и кладёт готовое в iCloud, чтобы смотреть на телефоне.",
  "Claude монтирует, ты творишь.",
  "И эту анимацию тоже сделал Claude.",
  "Хочешь так же? Напиши в комментариях слово «монтаж».",
];

// Слова: время внутри реплики делим по длине слова (озвучка ровная), реплика берёт границы из Fish.
type Wd = { t: string; f: number };
type Chunk = { words: Wd[]; from: number; to: number };
const CHUNKS: Chunk[] = [];
DISPLAY.forEach((text, li) => {
  const raw = text.split(/\s+/);
  const weights = raw.map((w) => w.replace(/[^\p{L}\p{N}]/gu, "").length + 1.5);
  const total = weights.reduce((a, b) => a + b, 0);
  const t0 = LINES[li].start;
  const t1 = LINES[li].end;
  let acc = 0;
  const words: Wd[] = raw.map((w, i) => {
    const f = sec(t0 + ((t1 - t0) * acc) / total);
    acc += weights[i];
    return { t: w, f };
  });
  let cur: Wd[] = [];
  const flush = (): void => {
    if (cur.length) CHUNKS.push({ words: cur, from: cur[0].f, to: 0 });
    cur = [];
  };
  words.forEach((w) => {
    cur.push(w);
    const end = /[.?!]$/.test(w.t);
    const soft = /[,:]$/.test(w.t) && cur.length >= 2;
    if (cur.length >= 3 || end || soft) flush();
  });
  flush();
});
CHUNKS.forEach((c, i) => {
  c.to = i + 1 < CHUNKS.length ? Math.min(CHUNKS[i + 1].from, c.from + 75) : HOWTO_FRAMES;
  if (i + 1 < CHUNKS.length && CHUNKS[i + 1].from - c.from > 75) c.to = c.from + 75;
});

// ---------- Общие куски ----------
const Background: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / FPS;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(180deg,#07125f 0%,#1646d0 40%,#38b6ff 80%,#9cf3ff 100%)" }}>
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            width: 780,
            height: 780,
            borderRadius: "50%",
            left: 540 + Math.cos(t * 0.5 + i * 2.1) * 380 - 390,
            top: 800 + Math.sin(t * 0.4 + i * 1.7) * 640 - 390 + i * 120,
            background: `radial-gradient(circle,${["rgba(120,200,255,.42)", "rgba(80,120,255,.42)", "rgba(190,240,255,.32)"][i]},transparent 65%)`,
            filter: "blur(30px)",
          }}
        />
      ))}
      {Array.from({ length: 22 }).map((_, i) => {
        const x = (i * 197) % 1080;
        const y = 1960 - ((t * (30 + ((i * 29) % 50)) + i * 150) % 2040);
        const s = 5 + (i % 4) * 3;
        return <div key={i} style={{ position: "absolute", left: x, top: y, width: s, height: s, borderRadius: "50%", background: "rgba(255,255,255,.5)", opacity: 0.25 + (i % 3) * 0.15 }} />;
      })}
    </AbsoluteFill>
  );
};

const GOLD = "linear-gradient(100deg,#b8821f 0%,#ffe9a0 35%,#d9a52e 60%,#b8821f 100%)";

const Glass: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode }> = ({ style, children }) => (
  <div
    style={{
      borderRadius: 34,
      background: "linear-gradient(135deg,rgba(255,255,255,.3),rgba(255,255,255,.12))",
      backdropFilter: "blur(22px) saturate(1.4)",
      WebkitBackdropFilter: "blur(22px) saturate(1.4)",
      border: "1.5px solid rgba(255,255,255,.55)",
      boxShadow: "0 22px 50px rgba(0,15,80,.35), inset 0 1px 0 rgba(255,255,255,.65)",
      ...style,
    }}
  >
    {children}
  </div>
);

const Window: React.FC<{ title: string; style?: React.CSSProperties; children?: React.ReactNode }> = ({ title, style, children }) => (
  <Glass style={{ overflow: "hidden", ...style }}>
    <div style={{ height: 60, display: "flex", alignItems: "center", gap: 10, padding: "0 24px", borderBottom: "1.5px solid rgba(255,255,255,.3)", background: "rgba(255,255,255,.12)" }}>
      {["#ff7a7a", "#ffd166", "#5ee19a"].map((c) => (
        <div key={c} style={{ width: 16, height: 16, borderRadius: "50%", background: c, opacity: 0.9 }} />
      ))}
      <div style={{ marginLeft: 16, fontFamily: SANS, fontWeight: 500, fontSize: 26, color: "rgba(255,255,255,.9)" }}>{title}</div>
    </div>
    {children}
  </Glass>
);

const Cursor: React.FC<{ keys: { f: number; x: number; y: number }[]; clicks?: number[] }> = ({ keys, clicks = [] }) => {
  const frame = useCurrentFrame();
  const xs = keys.map((k) => k.f);
  const x = interpolate(frame, xs, keys.map((k) => k.x), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const y = interpolate(frame, xs, keys.map((k) => k.y), { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const show = lin(frame, keys[0].f - 6, keys[0].f);
  const press = clicks.some((c) => frame >= c && frame < c + 5) ? 0.86 : 1;
  return (
    <>
      {clicks.map((c, i) => {
        const p = lin(frame, c, c + 16);
        if (p <= 0 || p >= 1) return null;
        return <div key={i} style={{ position: "absolute", left: x - 30, top: y - 30, width: 60, height: 60, borderRadius: "50%", border: "4px solid rgba(255,255,255,.9)", opacity: 1 - p, transform: `scale(${0.4 + p})` }} />;
      })}
      <svg width="54" height="54" viewBox="0 0 24 24" style={{ position: "absolute", left: x - 6, top: y - 4, opacity: show, transform: `scale(${press})`, filter: "drop-shadow(0 6px 8px rgba(0,10,60,.45))" }}>
        <path d="M5 3l14 7-6 2-2 6z" fill="#fff" stroke="#0a1a6e" strokeWidth="1.4" strokeLinejoin="round" />
      </svg>
    </>
  );
};

// Оболочка сцены: мягкое появление и уход.
const Shell: React.FC<{ d: number; children: React.ReactNode }> = ({ d, children }) => {
  const f = useCurrentFrame();
  const inP = prog(f, 0, 16);
  const out = lin(f, d - 9, d);
  return (
    <AbsoluteFill style={{ opacity: inP * (1 - out), transform: `translateY(${(1 - inP) * 24 - out * 10}px)`, filter: `blur(${(1 - inP) * 8 + out * 5}px)` }}>
      {children}
    </AbsoluteFill>
  );
};

// Шапка шага: значок «шаг N», плашка с названием, подпись.
const StepHeader: React.FC<{ n: number; title: string; sub: string }> = ({ n, title, sub }) => {
  const f = useCurrentFrame();
  const b = prog(f, 2, 22);
  const t = prog(f, 8, 30);
  const s = prog(f, 16, 38);
  return (
    <div style={{ position: "absolute", left: 65, top: 275, width: 950 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
        <div style={{ width: 118, height: 118, borderRadius: "50%", flex: "none", background: GOLD, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: "0 0 40px rgba(255,214,102,.55), 0 14px 30px rgba(0,15,80,.4)", transform: `scale(${0.7 + b * 0.3}) rotate(${(1 - b) * -40}deg)`, opacity: b }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 20, letterSpacing: "0.18em", color: "#3a2300" }}>ШАГ</div>
          <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 62, lineHeight: 0.9, color: "#2a1600" }}>{n}</div>
        </div>
        <Glass style={{ padding: "20px 34px", opacity: t, transform: `translateX(${(1 - t) * 40}px)`, clipPath: `inset(0 ${(1 - t) * 100}% 0 0 round 34px)` }}>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 52, lineHeight: 1.05, color: "#fff", letterSpacing: "-0.02em", textShadow: "0 2px 14px rgba(0,15,80,.55)" }}>{title}</div>
        </Glass>
      </div>
      <div style={{ marginTop: 18, marginLeft: 140, fontFamily: SANS, fontWeight: 500, fontSize: 30, color: "rgba(255,255,255,.92)", textShadow: "0 2px 10px rgba(0,15,80,.6)", opacity: s, transform: `translateY(${(1 - s) * 14}px)` }}>{sub}</div>
    </div>
  );
};

const Icon: React.FC<{ children: React.ReactNode; size?: number }> = ({ children, size = 44 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
    {children}
  </svg>
);
const ICON_VIDEO = (
  <>
    <rect x="3" y="6" width="13" height="12" rx="3" />
    <path d="M16 10.5l5-3v9l-5-3z" />
  </>
);
const ICON_CHAT = <path d="M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-7l-5 4v-4H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z" />;
const ICON_CLOUD = <path d="M7 18a4 4 0 0 1-.6-7.96A6 6 0 0 1 18 9.5 4.3 4.3 0 0 1 17.5 18z" />;
const ICON_FILE = (
  <>
    <path d="M6 3h8l5 5v13H6z" />
    <path d="M14 3v5h5" />
  </>
);
const ICON_CHECK = <path d="M5 12.5l4.5 4.5L19 7.5" />;
const ICON_SCISSORS = (
  <>
    <circle cx="6" cy="6.5" r="2.5" />
    <circle cx="6" cy="17.5" r="2.5" />
    <path d="M8 8l12 9M8 16L20 7" />
  </>
);

const Chip: React.FC<{ icon: React.ReactNode; tone?: "white" | "gold" | "green" | "red" }> = ({ icon, tone = "white" }) => {
  const bg = { white: "linear-gradient(145deg,#fff,#cfe6ff)", gold: GOLD, green: "linear-gradient(145deg,#b6ffd9,#2fd08a)", red: "linear-gradient(145deg,#ffd0d4,#ff6a78)" }[tone];
  const fg = { white: "#1646d0", gold: "#2a1600", green: "#05452a", red: "#6b0012" }[tone];
  return <div style={{ width: 96, height: 96, borderRadius: 30, background: bg, color: fg, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 10px 24px rgba(0,15,80,.35)" }}>{icon}</div>;
};

// ---------- Сцена 0: хук ----------
const SceneHook: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 4, 30);
  const b = prog(f, 14, 40);
  const c = prog(f, 34, 60);
  const plus = 1 + Math.sin(f / 7) * 0.08;
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 330, width: 1080, textAlign: "center" }}>
        <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 168, lineHeight: 0.98, letterSpacing: 2, backgroundImage: GOLD, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: "drop-shadow(0 8px 18px rgba(0,10,60,.5))", opacity: a, transform: `translateY(${(1 - a) * 50}px) scale(${0.92 + a * 0.08})` }}>МОНТАЖ</div>
        <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 168, lineHeight: 0.98, letterSpacing: 2, backgroundImage: GOLD, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: "drop-shadow(0 8px 18px rgba(0,10,60,.5))", opacity: b, transform: `translateY(${(1 - b) * 50}px) scale(${0.92 + b * 0.08})` }}>ЗА ТЕБЯ</div>
      </div>
      <div style={{ position: "absolute", top: 780, width: 1080, display: "flex", justifyContent: "center", alignItems: "center", gap: 36, opacity: c, transform: `translateY(${(1 - c) * 30}px)` }}>
        <Glass style={{ width: 170, height: 170, display: "flex", alignItems: "center", justifyContent: "center", color: "#fff" }}>
          <Icon size={96}>{ICON_VIDEO}</Icon>
        </Glass>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 90, color: "#ffe066", transform: `scale(${plus})`, textShadow: "0 0 30px rgba(255,224,102,.6)" }}>+</div>
        <Glass style={{ width: 170, height: 170, display: "flex", alignItems: "center", justifyContent: "center", color: "#fff" }}>
          <Icon size={96}>{ICON_CHAT}</Icon>
        </Glass>
      </div>
      <div style={{ position: "absolute", top: 1000, width: 1080, textAlign: "center", fontFamily: SANS, fontWeight: 500, fontSize: 38, color: "#fff", textShadow: "0 2px 12px rgba(0,15,80,.6)", opacity: prog(f, 50, 76) }}>
        сырое видео → готовый ролик
      </div>
    </Shell>
  );
};

// ---------- Сцена 1: iCloud ----------
const SceneUpload: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const chips = prog(f, 22, 46);
  const move = prog(f, 60, 118);
  const bar = lin(f, 120, 170);
  const done = prog(f, 172, 190);
  const fileX = interpolate(move, [0, 1], [90, 400]);
  const fileY = interpolate(move, [0, 1], [700, 470]);
  return (
    <Shell d={d}>
      <StepHeader n={1} title="Положи видео в iCloud" sub="чат принимает до 30 МБ, iCloud любой размер" />
      <div style={{ position: "absolute", left: 65, top: 520, width: 950, display: "flex", gap: 30, opacity: chips, transform: `translateY(${(1 - chips) * 20}px)` }}>
        <Glass style={{ flex: 1, padding: 22, display: "flex", alignItems: "center", gap: 18 }}>
          <Chip icon={<Icon>{ICON_CHAT}</Icon>} tone="red" />
          <div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: "#fff", position: "relative" }}>в чат: до 30 МБ<div style={{ position: "absolute", left: 0, top: "52%", height: 4, background: "#ff7a86", width: `${prog(f, 40, 62) * 100}%` }} /></div>
            <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "rgba(255,255,255,.8)" }}>файл 59 МБ не пройдёт</div>
          </div>
        </Glass>
        <Glass style={{ flex: 1, padding: 22, display: "flex", alignItems: "center", gap: 18 }}>
          <Chip icon={<Icon>{ICON_CLOUD}</Icon>} tone="green" />
          <div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32, color: "#fff" }}>iCloud Drive</div>
            <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "rgba(255,255,255,.8)" }}>любой размер</div>
          </div>
        </Glass>
      </div>
      <Window title="Файлы · iCloud Drive" style={{ position: "absolute", left: 65, top: 690, width: 950, height: 380 }}>
        {["Реклама.pdf", "Фото.zip", "Музыка.mp3"].map((n, i) => (
          <div key={n} style={{ margin: "14px 28px 0", padding: "12px 16px", borderRadius: 18, background: "rgba(255,255,255,.14)", fontFamily: SANS, fontWeight: 500, fontSize: 28, color: "rgba(255,255,255,.85)", display: "flex", gap: 14, alignItems: "center" }}>
            <Icon size={30}>{ICON_FILE}</Icon>
            {n}
          </div>
        ))}
      </Window>
      <div style={{ position: "absolute", left: 65 + fileX - 90, top: fileY - 20 + 330, opacity: lin(f, 56, 66), pointerEvents: "none", display: f > 118 ? "none" : "block" }}>
        <Glass style={{ padding: "14px 22px", display: "flex", alignItems: "center", gap: 14, background: "linear-gradient(135deg,rgba(255,255,255,.55),rgba(255,255,255,.3))" }}>
          <Icon size={34}>{ICON_VIDEO}</Icon>
          <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 28, color: "#fff" }}>Файлик.MP4</span>
        </Glass>
      </div>
      <div style={{ position: "absolute", left: 93, top: 984, width: 894, opacity: lin(f, 116, 124) }}>
        <div style={{ padding: "12px 16px", borderRadius: 18, background: "rgba(255,255,255,.28)", display: "flex", alignItems: "center", gap: 14 }}>
          <Icon size={30}>{ICON_VIDEO}</Icon>
          <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 28, color: "#fff" }}>Файлик.MP4 · 59 МБ</span>
          <div style={{ marginLeft: "auto", width: 300, height: 14, borderRadius: 7, background: "rgba(255,255,255,.25)", overflow: "hidden" }}>
            <div style={{ width: `${bar * 100}%`, height: "100%", background: "linear-gradient(90deg,#7df3ff,#2fd08a)" }} />
          </div>
          <div style={{ width: 40, color: "#7dffc4", opacity: done, transform: `scale(${0.6 + done * 0.4})` }}>
            <Icon size={36}>{ICON_CHECK}</Icon>
          </div>
        </div>
      </div>
      <Cursor keys={[{ f: 50, x: 150, y: 1000 }, { f: 62, x: 160, y: 1030 }, { f: 118, x: 480, y: 1010 }, { f: 160, x: 540, y: 1020 }]} clicks={[62]} />
    </Shell>
  );
};

// ---------- Сцена 2: формат и расшифровка ----------
const WORDS_DEMO = [
  ["0:00.39", "а"],
  ["0:00.67", "вот"],
  ["0:00.83", "такую"],
  ["0:01.07", "штуку"],
  ["0:01.39", "он"],
  ["0:01.67", "сделал"],
];
const SceneTranscribe: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 22, 48);
  const arrow = prog(f, 40, 66);
  const b = prog(f, 56, 84);
  const box = prog(f, 80, 106);
  return (
    <Shell d={d}>
      <StepHeader n={2} title="Формат и расшифровка" sub="MOV с iPhone → mp4, речь → слова с таймкодами" />
      <div style={{ position: "absolute", left: 65, top: 540, width: 950, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <Glass style={{ width: 380, padding: 26, opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "rgba(255,255,255,.8)" }}>с телефона</div>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 56, color: "#fff" }}>.MOV</div>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "#ffb0b8" }}>HEVC, тормозит</div>
        </Glass>
        <div style={{ width: 150, height: 14, borderRadius: 7, background: "rgba(255,255,255,.3)", overflow: "hidden" }}>
          <div style={{ width: `${arrow * 100}%`, height: "100%", background: "linear-gradient(90deg,#ffe066,#fff)" }} />
        </div>
        <Glass style={{ width: 380, padding: 26, opacity: b, transform: `translateY(${(1 - b) * 24}px)` }}>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "rgba(255,255,255,.8)" }}>для монтажа</div>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 56, color: "#fff" }}>.mp4</div>
          <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "#8bffd0" }}>H.264, быстро</div>
        </Glass>
      </div>
      <Window title="расшифровка" style={{ position: "absolute", left: 65, top: 760, width: 950, height: 320, opacity: box }}>
        <div style={{ padding: "14px 30px", display: "grid", gridTemplateColumns: "1fr 1fr", gap: "10px 40px" }}>
          {WORDS_DEMO.map(([tc, w], i) => {
            const p = prog(f, 100 + i * 9, 114 + i * 9);
            return (
              <div key={i} style={{ display: "flex", alignItems: "baseline", gap: 18, opacity: p, transform: `translateX(${(1 - p) * 24}px)` }}>
                <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: "#ffe066" }}>{tc}</span>
                <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: "#fff" }}>{w}</span>
              </div>
            );
          })}
        </div>
      </Window>
    </Shell>
  );
};

// ---------- Сцена 3: вырезаем запинки ----------
const SceneCut: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 20, 46);
  const collapse = prog(f, 70, 118);
  const W = 880;
  const parts = [{ w: 300 }, { w: 90, gap: true }, { w: 250 }, { w: 120, gap: true }, { w: 220 }];
  let x = 0;
  const blocks = parts.map((p) => {
    const w = p.gap ? p.w * (1 - collapse) : p.w;
    const out = { x, w, gap: !!p.gap };
    x += w;
    return out;
  });
  const total = x;
  const scissorsX = interpolate(f, [50, 70, 96, 118], [blocks[1].x + 20, blocks[1].x + 40, 300 + 90 * (1 - 0) * 0 + 260, 560], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Shell d={d}>
      <StepHeader n={3} title="Вырезает запинки и паузы" sub="по словам, склейка в один плавный файл" />
      <Window title="таймлайн" style={{ position: "absolute", left: 65, top: 560, width: 950, height: 420, opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>
        <div style={{ position: "relative", margin: "70px 35px 0", height: 130 }}>
          {blocks.map((b, i) =>
            b.gap ? (
              <div key={i} style={{ position: "absolute", left: b.x, width: Math.max(b.w, 0), height: 130, borderRadius: 14, overflow: "hidden", background: "repeating-linear-gradient(45deg,#ff4d5e,#ff4d5e 9px,#c91f35 9px,#c91f35 18px)", opacity: Math.min(1, b.w / 10) }} />
            ) : (
              <div key={i} style={{ position: "absolute", left: b.x, width: b.w - 6, height: 130, borderRadius: 14, background: "linear-gradient(135deg,#7df3ff,#2ea8ff)", border: "2px solid rgba(255,255,255,.8)", boxShadow: "0 8px 18px rgba(0,15,80,.3)" }} />
            )
          )}
          <div style={{ position: "absolute", left: scissorsX - 22, top: -62, color: "#fff", opacity: lin(f, 44, 56) * (1 - lin(f, 118, 130)), filter: "drop-shadow(0 6px 10px rgba(0,10,60,.5))" }}>
            <Icon size={58}>{ICON_SCISSORS}</Icon>
          </div>
        </div>
        <div style={{ margin: "40px 35px 0", display: "flex", justifyContent: "space-between", fontFamily: SANS, fontWeight: 700, fontSize: 30 }}>
          <span style={{ color: "#8bffd0" }}>оставил</span>
          <span style={{ color: "#ffb0b8" }}>запинки и паузы</span>
          <span style={{ color: "#ffe066", opacity: collapse }}>−{(2.2 * collapse).toFixed(1).replace(".", ",")} с</span>
        </div>
        <div style={{ margin: "12px 35px 0", height: 6, width: (total / W) * 880, background: "rgba(255,255,255,.35)", borderRadius: 3 }} />
      </Window>
    </Shell>
  );
};

// ---------- Сцена 4: субтитры, плашки, звуки ----------
const SceneStyle: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 18, 44);
  const plaque = prog(f, 56, 80);
  const bars = Array.from({ length: 26 }, (_, i) => 0.25 + 0.75 * Math.abs(Math.sin(f / 5 + i * 0.7) * Math.cos(f / 11 + i)));
  const words = ["она", "всё", "ещё", "довольно", "шаблонная"];
  return (
    <Shell d={d}>
      <StepHeader n={4} title="Субтитры, плашки, звук" sub="в нашем стиле, без эмодзи" />
      <Glass style={{ position: "absolute", left: 90, top: 540, width: 900, height: 506, overflow: "hidden", opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>
        <div style={{ position: "absolute", inset: 0, transform: "translateZ(0)" }}>
          <Sequence from={-150}>
            <OffthreadVideo src={staticFile("primer-shlem-cut.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </Sequence>
        </div>
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(0deg,rgba(0,12,60,.75),transparent 50%)" }} />
        <div style={{ position: "absolute", bottom: 26, width: "100%", textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 54, color: "#fffaf0", textShadow: "0 0 18px rgba(255,214,160,.5), 0 2px 12px rgba(0,0,0,.6)" }}>
          {words.map((w, i) => {
            const p = prog(f, 36 + i * 9, 48 + i * 9);
            return <span key={i} style={{ display: "inline-block", marginRight: 14, opacity: p, transform: `translateY(${(1 - p) * 22}px)`, filter: `blur(${(1 - p) * 8}px)` }}>{w}</span>;
          })}
        </div>
        <div style={{ position: "absolute", right: 24, top: 24, opacity: plaque, transform: `translateY(${(1 - plaque) * 22}px)`, filter: `blur(${(1 - plaque) * 6}px)` }}>
          <Glass style={{ padding: "12px 22px", display: "flex", alignItems: "center", gap: 14, borderRadius: 24 }}>
            <div style={{ width: 52, height: 52, borderRadius: 16, background: "linear-gradient(145deg,#fff,#cfe6ff)", color: "#1646d0", display: "flex", alignItems: "center", justifyContent: "center" }}>
              <Icon size={30}>
                <rect x="4" y="4" width="16" height="6" rx="2" />
                <rect x="4" y="14" width="16" height="6" rx="2" />
              </Icon>
            </div>
            <div>
              <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 17, letterSpacing: "0.14em", color: "rgba(255,255,255,.8)" }}>МИНУС</div>
              <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 34, color: "#fff" }}>шаблонно</div>
            </div>
          </Glass>
        </div>
      </Glass>
      <div style={{ position: "absolute", left: 90, top: 1070, width: 900, height: 80, display: "flex", alignItems: "center", gap: 7 }}>
        {bars.map((v, i) => (
          <div key={i} style={{ flex: 1, height: 70 * v * lin(f, 70, 90), borderRadius: 5, background: "linear-gradient(180deg,#fff,#7df3ff)", opacity: 0.9 }} />
        ))}
      </div>
    </Shell>
  );
};

// ---------- Сцена 5: до / после и телефон ----------
const SceneResult: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 18, 46);
  const fly = prog(f, 90, 140);
  const phone = prog(f, 130, 170);
  return (
    <Shell d={d}>
      <StepHeader n={5} title="До и после на телефон" sub="сверху монтаж, снизу оригинал, готовое в iCloud" />
      <div style={{ position: "absolute", left: 65, top: 540, width: 950, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <Glass style={{ width: 400, height: 540, padding: 18, opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>
          <div style={{ height: 216, borderRadius: 20, overflow: "hidden", position: "relative" }}>
            <Sequence from={-60}>
              <OffthreadVideo src={staticFile("primer-shlem-cut.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </Sequence>
            <div style={{ position: "absolute", left: 12, bottom: 8, fontFamily: SERIF, fontWeight: 700, fontSize: 32, backgroundImage: GOLD, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>CLAUDE</div>
          </div>
          <div style={{ height: 216, marginTop: 18, borderRadius: 20, overflow: "hidden", position: "relative" }}>
            <Sequence from={-60}>
              <OffthreadVideo src={staticFile("primer-shlem.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", filter: "saturate(.85)" }} />
            </Sequence>
            <div style={{ position: "absolute", left: 12, bottom: 8, fontFamily: SERIF, fontWeight: 700, fontSize: 32, backgroundImage: GOLD, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent" }}>ORIGINAL</div>
          </div>
        </Glass>
        <div style={{ width: 120, display: "flex", flexDirection: "column", alignItems: "center", color: "#fff", opacity: lin(f, 80, 96) }}>
          <div style={{ transform: `translateX(${(fly - 0.5) * 30}px)` }}>
            <Icon size={80}>{ICON_CLOUD}</Icon>
          </div>
          <div style={{ marginTop: 14, width: 100, height: 8, borderRadius: 4, background: "rgba(255,255,255,.3)", overflow: "hidden" }}>
            <div style={{ width: `${fly * 100}%`, height: "100%", background: "#ffe066" }} />
          </div>
        </div>
        <div style={{ width: 360, height: 540, borderRadius: 54, padding: 12, background: "linear-gradient(145deg,#0b1a5e,#050d3a)", border: "3px solid rgba(255,255,255,.7)", boxShadow: "0 24px 50px rgba(0,15,80,.5)", opacity: phone, transform: `translateY(${(1 - phone) * 60}px) scale(${0.92 + phone * 0.08})`, overflow: "hidden", position: "relative" }}>
          <div style={{ width: "100%", height: "100%", borderRadius: 42, overflow: "hidden", position: "relative" }}>
            <Sequence from={-140}>
              <OffthreadVideo src={staticFile("howto/proof.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </Sequence>
          </div>
          <div style={{ position: "absolute", top: 20, left: "50%", marginLeft: -50, width: 100, height: 22, borderRadius: 11, background: "#000" }} />
        </div>
      </div>
    </Shell>
  );
};

// ---------- Сцена 6: итог ----------
const ScenePayoff: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 4, 28);
  const b = prog(f, 18, 44);
  const g = (p: number): React.CSSProperties => ({ fontFamily: SERIF, fontWeight: 700, fontSize: 130, lineHeight: 1.02, backgroundImage: GOLD, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: "drop-shadow(0 8px 18px rgba(0,10,60,.5))", opacity: p, transform: `translateY(${(1 - p) * 40}px) scale(${0.94 + p * 0.06})` });
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 480, width: 1080, textAlign: "center" }}>
        <div style={g(a)}>CLAUDE монтирует</div>
        <div style={{ ...g(b), fontSize: 150, marginTop: 20 }}>ты творишь</div>
      </div>
    </Shell>
  );
};

// ---------- Сцена 7: доказательство ----------
const CODE = ["export const BeforeAfter = () => {", "  <Background />", "  <Title text=\"CLAUDE\" />", "  <Frame top><CutVideo /></Frame>", "  <Frame bottom><Original /></Frame>", "  <Captions /> <Glass plaques />"];
const SceneProof: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 4, 26);
  const render = lin(f, 30, 62);
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 300, width: 1080, textAlign: "center", fontFamily: SANS, fontWeight: 900, fontSize: 60, color: "#fff", textShadow: "0 2px 14px rgba(0,15,80,.6)", opacity: a }}>эту анимацию сделал Claude</div>
      <Window title="Claude Code · Remotion" style={{ position: "absolute", left: 65, top: 470, width: 950, height: 560, opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>
        <div style={{ padding: "22px 32px", fontFamily: "ui-monospace, Menlo, monospace", fontSize: 29, lineHeight: 1.55, color: "#e9f4ff" }}>
          {CODE.map((l, i) => {
            const n = Math.floor(lin(f, 8 + i * 5, 14 + i * 5) * l.length);
            return <div key={i} style={{ whiteSpace: "pre", color: i % 2 ? "#9ff3ff" : "#fff" }}>{l.slice(0, n)}</div>;
          })}
        </div>
        <div style={{ position: "absolute", left: 32, right: 32, bottom: 28 }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 26, color: "#fff", marginBottom: 10 }}>рендер {Math.round(render * 100)}%</div>
          <div style={{ height: 16, borderRadius: 8, background: "rgba(255,255,255,.25)", overflow: "hidden" }}>
            <div style={{ width: `${render * 100}%`, height: "100%", background: "linear-gradient(90deg,#7df3ff,#2fd08a)" }} />
          </div>
        </div>
      </Window>
    </Shell>
  );
};

// ---------- Сцена 8: призыв ----------
const SceneCta: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 6, 30);
  const text = "монтаж";
  const typed = Math.floor(lin(f, 40, 70) * text.length);
  const sent = prog(f, 84, 100);
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 330, width: 1080, textAlign: "center", fontFamily: SERIF, fontWeight: 700, fontSize: 112, lineHeight: 1.04, backgroundImage: GOLD, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: "drop-shadow(0 8px 18px rgba(0,10,60,.5))", opacity: a, transform: `translateY(${(1 - a) * 40}px)` }}>
        Пиши «монтаж»
      </div>
      <Window title="комментарии" style={{ position: "absolute", left: 90, top: 640, width: 900, height: 280, opacity: a }}>
        <div style={{ margin: "40px 36px 0", display: "flex", gap: 18, alignItems: "center" }}>
          <div style={{ width: 68, height: 68, borderRadius: "50%", background: "linear-gradient(145deg,#fff,#cfe6ff)", flex: "none" }} />
          <div style={{ flex: 1, height: 84, borderRadius: 42, background: "rgba(255,255,255,.85)", display: "flex", alignItems: "center", padding: "0 32px", fontFamily: SANS, fontWeight: 700, fontSize: 38, color: "#0a1a6e" }}>
            {text.slice(0, typed)}
            <span style={{ width: 3, height: 44, background: "#0a1a6e", marginLeft: 3, opacity: Math.floor(f / 8) % 2 }} />
          </div>
          <div style={{ width: 84, height: 84, borderRadius: "50%", background: GOLD, display: "flex", alignItems: "center", justifyContent: "center", color: "#2a1600", transform: `scale(${1 - (f >= 80 && f < 86 ? 0.12 : 0)})` }}>
            <Icon size={44}>
              <path d="M5 12h14M13 6l6 6-6 6" />
            </Icon>
          </div>
        </div>
      </Window>
      <Cursor keys={[{ f: 62, x: 640, y: 1010 }, { f: 80, x: 905, y: 820 }]} clicks={[82]} />
      {[0, 1, 2].map((i) => {
        const p = lin(f, 88 + i * 6, 124);
        return (
          <svg key={i} width="60" height="60" viewBox="0 0 24 24" style={{ position: "absolute", left: 820 + i * 40, top: 780 - p * 260, opacity: sent * (1 - p), transform: `scale(${0.6 + p * 0.6})` }}>
            <path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" fill="#ff6a8a" stroke="#fff" strokeWidth="1.2" />
          </svg>
        );
      })}
    </Shell>
  );
};

// ---------- Субтитры ----------
const CREAM = "#f6ead7";
const CREAM_BRIGHT = "#fffaf0";
const CapWord: React.FC<{ w: Wd; last: boolean; nextF: number }> = ({ w, last, nextF }) => {
  const frame = useCurrentFrame();
  const local = frame - w.f;
  const appear = interpolate(local, [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: E });
  const active = frame >= w.f && frame < nextF;
  return (
    <span
      style={{
        display: "inline-block",
        marginRight: last ? 0 : "0.26em",
        opacity: local < 0 ? 0 : appear,
        transform: `translateY(${(1 - appear) * 24}px) scale(${0.95 + 0.05 * appear})`,
        filter: `blur(${(1 - appear) * 8}px)`,
        color: active ? CREAM_BRIGHT : CREAM,
        textShadow: `0 0 ${active ? 24 : 14}px rgba(255,214,160,${active ? 0.6 : 0.2}), 0 2px 14px rgba(0,0,0,.6)`,
      }}
    >
      {w.t.replace(/[.,:?!«»]/g, "")}
    </span>
  );
};

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const chunk = CHUNKS.find((c) => frame >= c.from && frame < c.to);
  if (!chunk) return null;
  const exit = interpolate(frame, [chunk.to - 6, chunk.to], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const ws = chunk.words;
  const half = ws.length >= 3 ? Math.floor(ws.length / 2) : 0;
  const small = ws.slice(0, half);
  const big = ws.slice(half);
  const bigSize = big.some((w) => w.t.length > 11) ? 66 : 82;
  return (
    <div style={{ position: "absolute", left: 65, width: 950, top: 1118, height: 150, textAlign: "center", fontFamily: SANS, lineHeight: 1.08, opacity: exit, display: "flex", flexDirection: "column", justifyContent: "flex-end" }}>
      {small.length > 0 ? (
        <div style={{ fontSize: 44, fontWeight: 500, letterSpacing: "-0.01em" }}>
          {small.map((w, i) => (
            <CapWord key={i} w={w} last={i === small.length - 1} nextF={(small[i + 1] ?? big[0]).f} />
          ))}
        </div>
      ) : null}
      <div style={{ fontSize: bigSize, fontWeight: 700, letterSpacing: "-0.025em", marginTop: 4 }}>
        {big.map((w, i) => (
          <CapWord key={i} w={w} last={i === big.length - 1} nextF={(big[i + 1] ?? { f: chunk.to }).f} />
        ))}
      </div>
    </div>
  );
};

// ---------- Сборка ----------
const SCENES: React.FC<{ d: number }>[] = [SceneHook, SceneUpload, SceneTranscribe, SceneCut, SceneStyle, SceneResult, ScenePayoff, SceneProof, SceneCta];

export const HowTo: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#07125f", overflow: "hidden" }}>
      <Background />
      {SCENES.map((S, i) => (
        <Sequence key={i} from={SCENE_START[i]} durationInFrames={SCENE_END[i] - SCENE_START[i]}>
          <S d={SCENE_END[i] - SCENE_START[i]} />
        </Sequence>
      ))}
      <Captions />
      <Audio src={staticFile("howto/voice.wav")} volume={1} />
      <Audio src={staticFile("assets/music/mixkit-613.mp3")} volume={0.07} />
      {SCENE_START.map((s, i) => (
        <Sequence key={`s${i}`} from={Math.max(0, s)}>
          <Audio src={staticFile(`assets/sfx/${i === 6 || i === 8 ? "glass-pop.mp3" : "swish.wav"}`)} volume={0.22} />
        </Sequence>
      ))}
      {[SCENE_START[1] + 62, SCENE_START[8] + 82].map((s, i) => (
        <Sequence key={`c${i}`} from={s}>
          <Audio src={staticFile("assets/sfx/click.wav")} volume={0.3} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
