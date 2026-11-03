import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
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
export const HOWTO_MIN_FRAMES = 1372;

const { fontFamily: SANS } = loadOnest("normal", { weights: ["500", "700", "900"], subsets: ["cyrillic", "latin"] });


const INK = "#14214d";
const MUTED = "#6b7392";
const LINE = "rgba(20,33,77,.12)";
const ACC = "#2f5bff";
const ACC_SOFT = "#e8edff";
const GREEN = "#1fb67a";
const RED = "#ef5b6b";
const PAPER = "#f4f0e8";

const E = Easing.bezier(0.16, 1, 0.3, 1);
const prog = (f: number, a: number, b: number): number =>
  interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: E });
const lin = (f: number, a: number, b: number): number =>
  interpolate(f, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

// ---------- Сцены и тайминги ----------
const LINES = voice.lines;
const sec = (v: number): number => Math.round(v * FPS);
const SCENE_START = LINES.map((l, i) => (i === 0 ? 0 : sec(l.start - 0.15)));
const SCENE_END = SCENE_START.map((_, i) => SCENE_START[i + 1] ?? HOWTO_MIN_FRAMES);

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
  c.to = i + 1 < CHUNKS.length ? Math.min(CHUNKS[i + 1].from, c.from + 75) : HOWTO_MIN_FRAMES;
  if (i + 1 < CHUNKS.length && CHUNKS[i + 1].from - c.from > 75) c.to = c.from + 75;
});

// ---------- Общие куски ----------
const Background: React.FC = () => (
  <AbsoluteFill style={{ background: PAPER }}>
  </AbsoluteFill>
);


const Glass: React.FC<{ style?: React.CSSProperties; children?: React.ReactNode }> = ({ style, children }) => (
  <div
    style={{
      borderRadius: 28,
      background: "#fff",
      border: `1.5px solid ${LINE}`,
      boxShadow: "0 14px 34px rgba(20,33,77,.08)",
      ...style,
    }}
  >
    {children}
  </div>
);

const Window: React.FC<{ title: string; style?: React.CSSProperties; children?: React.ReactNode }> = ({ title, style, children }) => (
  <Glass style={{ overflow: "hidden", ...style }}>
    <div style={{ height: 56, display: "flex", alignItems: "center", gap: 9, padding: "0 24px", borderBottom: `1.5px solid ${LINE}`, background: "#faf8f3" }}>
      {[0, 1, 2].map((c) => (
        <div key={c} style={{ width: 13, height: 13, borderRadius: "50%", background: "#d9d4c8" }} />
      ))}
      <div style={{ marginLeft: 14, fontFamily: SANS, fontWeight: 500, fontSize: 24, color: MUTED }}>{title}</div>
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
        return <div key={i} style={{ position: "absolute", left: x - 30, top: y - 30, width: 60, height: 60, borderRadius: "50%", border: `3px solid ${ACC}`, opacity: 1 - p, transform: `scale(${0.4 + p})` }} />;
      })}
      <svg width="54" height="54" viewBox="0 0 24 24" style={{ position: "absolute", left: x - 6, top: y - 4, opacity: show, transform: `scale(${press})`, filter: "drop-shadow(0 5px 6px rgba(20,33,77,.25))" }}>
        <path d="M5 3l14 7-6 2-2 6z" fill={INK} stroke="#fff" strokeWidth="1.4" strokeLinejoin="round" />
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
    <AbsoluteFill style={{ opacity: inP * (1 - out), transform: `translateY(${(1 - inP) * 24 - out * 10}px)`, filter: `blur(${(1 - inP) * 6 + out * 4}px)` }}>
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
  const u = prog(f, 20, 44);
  return (
    <div style={{ position: "absolute", left: 65, top: 275, width: 950 }}>
      <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
        <div style={{ width: 92, height: 92, borderRadius: "50%", flex: "none", background: INK, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: SANS, fontWeight: 900, fontSize: 48, color: "#fff", transform: `scale(${0.8 + b * 0.2})`, opacity: b }}>{n}</div>
        <div style={{ opacity: t, transform: `translateY(${(1 - t) * 16}px)` }}>
          <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 56, lineHeight: 1.05, color: INK, letterSpacing: "-0.03em" }}>{title}</div>
          <div style={{ marginTop: 12, height: 6, width: 120 * u, borderRadius: 3, background: ACC }} />
        </div>
      </div>
      <div style={{ marginTop: 20, marginLeft: 118, fontFamily: SANS, fontWeight: 500, fontSize: 30, color: MUTED, opacity: s, transform: `translateY(${(1 - s) * 12}px)` }}>{sub}</div>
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
  const bg = { white: ACC_SOFT, gold: ACC_SOFT, green: "#dcf5ea", red: "#fde3e6" }[tone];
  const fg = { white: ACC, gold: ACC, green: GREEN, red: RED }[tone];
  return <div style={{ width: 84, height: 84, borderRadius: 26, background: bg, color: fg, display: "flex", alignItems: "center", justifyContent: "center", flex: "none" }}>{icon}</div>;
};

// ---------- Сцена 0: хук ----------
const SceneHook: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 4, 30);
  const b = prog(f, 14, 40);
  const c = prog(f, 34, 60);
  const big = (p: number, color: string): React.CSSProperties => ({ fontFamily: SANS, fontWeight: 900, fontSize: 190, lineHeight: 0.98, letterSpacing: "-0.05em", color, opacity: p, transform: `translateY(${(1 - p) * 40}px)` });
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 340, left: 65, width: 950 }}>
        <div style={big(a, INK)}>Монтаж</div>
        <div style={big(b, ACC)}>за тебя</div>
      </div>
      <div style={{ position: "absolute", top: 830, left: 65, display: "flex", alignItems: "center", gap: 26, opacity: c, transform: `translateY(${(1 - c) * 24}px)` }}>
        <Glass style={{ width: 150, height: 150, display: "flex", alignItems: "center", justifyContent: "center", color: INK }}>
          <Icon size={76}>{ICON_VIDEO}</Icon>
        </Glass>
        <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 70, color: MUTED }}>+</div>
        <Glass style={{ width: 150, height: 150, display: "flex", alignItems: "center", justifyContent: "center", color: INK }}>
          <Icon size={76}>{ICON_CHAT}</Icon>
        </Glass>
      </div>
      <div style={{ position: "absolute", top: 1030, left: 65, fontFamily: SANS, fontWeight: 500, fontSize: 36, color: MUTED, opacity: prog(f, 50, 76) }}>сырое видео → готовый ролик</div>
    </Shell>
  );
};

// ---------- Сцена 1: iCloud ----------
const FileRow: React.FC<{ name: string; strong?: boolean }> = ({ name, strong }) => (
  <div style={{ margin: "12px 26px 0", padding: "12px 18px", borderRadius: 16, background: strong ? ACC_SOFT : "#f6f3ec", fontFamily: SANS, fontWeight: strong ? 700 : 500, fontSize: 28, color: INK, display: "flex", gap: 14, alignItems: "center" }}>
    <Icon size={28}>{ICON_FILE}</Icon>
    {name}
  </div>
);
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
      <div style={{ position: "absolute", left: 65, top: 520, width: 950, display: "flex", gap: 24, opacity: chips, transform: `translateY(${(1 - chips) * 20}px)` }}>
        <Glass style={{ flex: 1, padding: 20, display: "flex", alignItems: "center", gap: 18 }}>
          <Chip icon={<Icon>{ICON_CHAT}</Icon>} tone="red" />
          <div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 31, color: INK, position: "relative" }}>в чат: до 30 МБ<div style={{ position: "absolute", left: 0, top: "52%", height: 4, background: RED, width: `${prog(f, 40, 62) * 100}%` }} /></div>
            <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 23, color: MUTED }}>файл 59 МБ не пройдёт</div>
          </div>
        </Glass>
        <Glass style={{ flex: 1, padding: 20, display: "flex", alignItems: "center", gap: 18 }}>
          <Chip icon={<Icon>{ICON_CLOUD}</Icon>} tone="green" />
          <div>
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 31, color: INK }}>iCloud Drive</div>
            <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 23, color: MUTED }}>любой размер</div>
          </div>
        </Glass>
      </div>
      <Window title="Файлы · iCloud Drive" style={{ position: "absolute", left: 65, top: 690, width: 950, height: 390 }}>
        <FileRow name="Реклама.pdf" />
        <FileRow name="Фото.zip" />
        <FileRow name="Музыка.mp3" />
        <div style={{ opacity: lin(f, 116, 124) }}>
          <div style={{ margin: "12px 26px 0", padding: "12px 18px", borderRadius: 16, background: ACC_SOFT, display: "flex", alignItems: "center", gap: 14 }}>
            <Icon size={28}>{ICON_VIDEO}</Icon>
            <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 28, color: INK }}>Файлик.MP4 · 59 МБ</span>
            <div style={{ marginLeft: "auto", width: 280, height: 12, borderRadius: 6, background: "#d5ddff", overflow: "hidden" }}>
              <div style={{ width: `${bar * 100}%`, height: "100%", background: ACC }} />
            </div>
            <div style={{ width: 38, color: GREEN, opacity: done, transform: `scale(${0.7 + done * 0.3})` }}>
              <Icon size={34}>{ICON_CHECK}</Icon>
            </div>
          </div>
        </div>
      </Window>
      <div style={{ position: "absolute", left: 65 + fileX - 90, top: fileY - 20 + 330, opacity: lin(f, 56, 66), display: f > 118 ? "none" : "block" }}>
        <Glass style={{ padding: "12px 20px", display: "flex", alignItems: "center", gap: 12, color: INK }}>
          <Icon size={30}>{ICON_VIDEO}</Icon>
          <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 27 }}>Файлик.MP4</span>
        </Glass>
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
const FormatCard: React.FC<{ tag: string; ext: string; note: string; noteColor: string; p: number }> = ({ tag, ext, note, noteColor, p }) => (
  <Glass style={{ width: 380, padding: 26, opacity: p, transform: `translateY(${(1 - p) * 20}px)` }}>
    <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: MUTED }}>{tag}</div>
    <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 58, color: INK, letterSpacing: "-0.03em" }}>{ext}</div>
    <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: noteColor }}>{note}</div>
  </Glass>
);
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
        <FormatCard tag="с телефона" ext=".MOV" note="HEVC, тормозит" noteColor={RED} p={a} />
        <div style={{ width: 150, height: 8, borderRadius: 4, background: "#dcd7ca", overflow: "hidden" }}>
          <div style={{ width: `${arrow * 100}%`, height: "100%", background: ACC }} />
        </div>
        <FormatCard tag="для монтажа" ext=".mp4" note="H.264, быстро" noteColor={GREEN} p={b} />
      </div>
      <Window title="расшифровка" style={{ position: "absolute", left: 65, top: 760, width: 950, height: 320, opacity: box }}>
        <div style={{ padding: "18px 34px", display: "grid", gridTemplateColumns: "1fr 1fr", gap: "12px 40px" }}>
          {WORDS_DEMO.map(([tc, w], i) => {
            const p = prog(f, 100 + i * 9, 114 + i * 9);
            return (
              <div key={i} style={{ display: "flex", alignItems: "baseline", gap: 18, opacity: p, transform: `translateX(${(1 - p) * 20}px)` }}>
                <span style={{ fontFamily: SANS, fontWeight: 500, fontSize: 24, color: ACC }}>{tc}</span>
                <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 38, color: INK }}>{w}</span>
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
  const parts = [{ w: 300 }, { w: 90, gap: true }, { w: 250 }, { w: 120, gap: true }, { w: 220 }];
  let x = 0;
  const blocks = parts.map((p) => {
    const w = p.gap ? p.w * (1 - collapse) : p.w;
    const out = { x, w, gap: !!p.gap };
    x += w;
    return out;
  });
  const scissorsX = interpolate(f, [50, 70, 96, 118], [blocks[1].x + 20, blocks[1].x + 40, 560, 560], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <Shell d={d}>
      <StepHeader n={3} title="Вырезает запинки и паузы" sub="по словам, склейка в один плавный файл" />
      <Window title="таймлайн" style={{ position: "absolute", left: 65, top: 560, width: 950, height: 380, opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>
        <div style={{ position: "relative", margin: "80px 35px 0", height: 120 }}>
          {blocks.map((b, i) => (
            <div key={i} style={{ position: "absolute", left: b.x, width: Math.max(b.gap ? b.w : b.w - 6, 0), height: 120, borderRadius: 14, background: b.gap ? RED : ACC, opacity: b.gap ? Math.min(0.9, b.w / 10) : 1 }} />
          ))}
          <div style={{ position: "absolute", left: scissorsX - 22, top: -66, color: INK, opacity: lin(f, 44, 56) * (1 - lin(f, 118, 130)) }}>
            <Icon size={56}>{ICON_SCISSORS}</Icon>
          </div>
        </div>
        <div style={{ margin: "40px 35px 0", display: "flex", justifyContent: "space-between", fontFamily: SANS, fontWeight: 700, fontSize: 30 }}>
          <span style={{ color: ACC }}>оставил</span>
          <span style={{ color: RED }}>запинки и паузы</span>
          <span style={{ color: INK, opacity: collapse }}>−{(2.2 * collapse).toFixed(1).replace(".", ",")} с</span>
        </div>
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
      <StepHeader n={4} title="Субтитры, плашки, звук" sub="карточки-интерфейсы, без эмодзи" />
      <Glass style={{ position: "absolute", left: 90, top: 540, width: 900, height: 506, overflow: "hidden", opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>
        <Sequence from={-150}>
          <OffthreadVideo src={staticFile("primer-shlem-cut.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </Sequence>
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(0deg,rgba(0,0,0,.6),transparent 50%)" }} />
        <div style={{ position: "absolute", bottom: 26, width: "100%", textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: 54, color: "#f6ead7", textShadow: "0 2px 12px rgba(0,0,0,.6)" }}>
          {words.map((w, i) => {
            const p = prog(f, 36 + i * 9, 48 + i * 9);
            return <span key={i} style={{ display: "inline-block", marginRight: 14, opacity: p, transform: `translateY(${(1 - p) * 18}px)`, filter: `blur(${(1 - p) * 6}px)` }}>{w}</span>;
          })}
        </div>
        <div style={{ position: "absolute", right: 24, top: 24, opacity: plaque, transform: `translateY(${(1 - plaque) * 16}px)` }}>
          <Glass style={{ padding: "12px 22px", display: "flex", alignItems: "center", gap: 14, borderRadius: 22 }}>
            <Chip icon={<Icon size={30}><rect x="4" y="4" width="16" height="6" rx="2" /><rect x="4" y="14" width="16" height="6" rx="2" /></Icon>} tone="white" />
            <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 34, color: INK }}>шаблонно</div>
          </Glass>
        </div>
      </Glass>
      <div style={{ position: "absolute", left: 90, top: 1070, width: 900, height: 80, display: "flex", alignItems: "center", gap: 7 }}>
        {bars.map((v, i) => (
          <div key={i} style={{ flex: 1, height: 70 * v * lin(f, 70, 90), borderRadius: 5, background: ACC, opacity: 0.85 }} />
        ))}
      </div>
    </Shell>
  );
};

// ---------- Сцена 5: до / после и телефон ----------
const Pill: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 12, bottom: 10, padding: "4px 14px", borderRadius: 14, background: INK, color: "#fff", fontFamily: SANS, fontWeight: 700, fontSize: 22, letterSpacing: "0.06em" }}>{text}</div>
);
const SceneResult: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 18, 46);
  const fly = prog(f, 90, 140);
  const phone = prog(f, 130, 170);
  return (
    <Shell d={d}>
      <StepHeader n={5} title="До и после на телефон" sub="сверху монтаж, снизу оригинал, готовое в iCloud" />
      <div style={{ position: "absolute", left: 65, top: 540, width: 950, display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <Glass style={{ width: 400, height: 540, padding: 18, opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>
          <div style={{ height: 216, borderRadius: 18, overflow: "hidden", position: "relative" }}>
            <Sequence from={-60}>
              <OffthreadVideo src={staticFile("primer-shlem-cut.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </Sequence>
            <Pill text="CLAUDE" />
          </div>
          <div style={{ height: 216, marginTop: 18, borderRadius: 18, overflow: "hidden", position: "relative" }}>
            <Sequence from={-60}>
              <OffthreadVideo src={staticFile("primer-shlem.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            </Sequence>
            <Pill text="ORIGINAL" />
          </div>
        </Glass>
        <div style={{ width: 120, display: "flex", flexDirection: "column", alignItems: "center", color: ACC, opacity: lin(f, 80, 96) }}>
          <div style={{ transform: `translateX(${(fly - 0.5) * 30}px)` }}>
            <Icon size={76}>{ICON_CLOUD}</Icon>
          </div>
          <div style={{ marginTop: 14, width: 100, height: 8, borderRadius: 4, background: "#dcd7ca", overflow: "hidden" }}>
            <div style={{ width: `${fly * 100}%`, height: "100%", background: ACC }} />
          </div>
        </div>
        <div style={{ width: 360, height: 540, borderRadius: 54, padding: 12, background: INK, boxShadow: "0 22px 44px rgba(20,33,77,.25)", opacity: phone, transform: `translateY(${(1 - phone) * 50}px)`, overflow: "hidden", position: "relative" }}>
          <div style={{ width: "100%", height: "100%", borderRadius: 42, overflow: "hidden", position: "relative", background: PAPER }}>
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
  const g = (p: number, color: string, size: number): React.CSSProperties => ({ fontFamily: SANS, fontWeight: 900, fontSize: size, lineHeight: 1.02, letterSpacing: "-0.04em", color, opacity: p, transform: `translateY(${(1 - p) * 36}px)` });
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 460, left: 65, width: 950 }}>
        <div style={g(a, INK, 120)}>Claude монтирует</div>
        <div style={{ ...g(b, ACC, 150), marginTop: 18 }}>ты творишь</div>
      </div>
    </Shell>
  );
};

// ---------- Сцена 7: доказательство ----------
const CODE = ["export const BeforeAfter = () => {", "  <Background />", "  <Title text=\"CLAUDE\" />", "  <Frame top><CutVideo /></Frame>", "  <Frame bottom><Original /></Frame>", "  <Captions /> <Plaques />"];
const SceneProof: React.FC<{ d: number }> = ({ d }) => {
  const f = useCurrentFrame();
  const a = prog(f, 4, 26);
  const render = lin(f, 30, 62);
  return (
    <Shell d={d}>
      <div style={{ position: "absolute", top: 300, left: 65, fontFamily: SANS, fontWeight: 900, fontSize: 58, letterSpacing: "-0.03em", color: INK, opacity: a }}>Эту анимацию сделал Claude</div>
      <Window title="Claude Code · Remotion" style={{ position: "absolute", left: 65, top: 450, width: 950, height: 560, opacity: a, transform: `translateY(${(1 - a) * 24}px)` }}>
        <div style={{ padding: "22px 32px", fontFamily: "ui-monospace, Menlo, monospace", fontSize: 28, lineHeight: 1.55 }}>
          {CODE.map((l, i) => {
            const n = Math.floor(lin(f, 8 + i * 5, 14 + i * 5) * l.length);
            return <div key={i} style={{ whiteSpace: "pre", color: i % 2 ? ACC : INK }}>{l.slice(0, n)}</div>;
          })}
        </div>
        <div style={{ position: "absolute", left: 32, right: 32, bottom: 28 }}>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 26, color: INK, marginBottom: 10 }}>рендер {Math.round(render * 100)}%</div>
          <div style={{ height: 14, borderRadius: 7, background: "#d5ddff", overflow: "hidden" }}>
            <div style={{ width: `${render * 100}%`, height: "100%", background: ACC }} />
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
      <div style={{ position: "absolute", top: 330, left: 65, fontFamily: SANS, fontWeight: 900, fontSize: 118, lineHeight: 1.02, letterSpacing: "-0.045em", color: INK, opacity: a, transform: `translateY(${(1 - a) * 36}px)` }}>
        Пиши<br />
        <span style={{ color: ACC }}>«монтаж»</span>
      </div>
      <Window title="комментарии" style={{ position: "absolute", left: 90, top: 700, width: 900, height: 260, opacity: a }}>
        <div style={{ margin: "36px 32px 0", display: "flex", gap: 18, alignItems: "center" }}>
          <div style={{ width: 64, height: 64, borderRadius: "50%", background: ACC_SOFT, flex: "none" }} />
          <div style={{ flex: 1, height: 80, borderRadius: 40, background: "#f6f3ec", display: "flex", alignItems: "center", padding: "0 30px", fontFamily: SANS, fontWeight: 700, fontSize: 36, color: INK }}>
            {text.slice(0, typed)}
            <span style={{ width: 3, height: 42, background: INK, marginLeft: 3, opacity: Math.floor(f / 8) % 2 }} />
          </div>
          <div style={{ width: 80, height: 80, borderRadius: "50%", background: ACC, display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", transform: `scale(${1 - (f >= 80 && f < 86 ? 0.12 : 0)})` }}>
            <Icon size={42}>
              <path d="M5 12h14M13 6l6 6-6 6" />
            </Icon>
          </div>
        </div>
      </Window>
      <Cursor keys={[{ f: 62, x: 640, y: 1040 }, { f: 80, x: 905, y: 880 }]} clicks={[82]} />
      {[0, 1, 2].map((i) => {
        const p = lin(f, 88 + i * 6, 124);
        return (
          <svg key={i} width="56" height="56" viewBox="0 0 24 24" style={{ position: "absolute", left: 820 + i * 40, top: 840 - p * 240, opacity: sent * (1 - p), transform: `scale(${0.6 + p * 0.6})` }}>
            <path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.6-7 10-7 10z" fill={RED} />
          </svg>
        );
      })}
    </Shell>
  );
};

// ---------- Субтитры ----------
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
        transform: `translateY(${(1 - appear) * 22}px) scale(${0.96 + 0.04 * appear})`,
        filter: `blur(${(1 - appear) * 7}px)`,
        color: active ? ACC : INK,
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
    <div style={{ position: "absolute", left: 65, width: 950, top: 1118, height: 150, textAlign: "left", fontFamily: SANS, lineHeight: 1.08, opacity: exit, display: "flex", flexDirection: "column", justifyContent: "flex-end" }}>
      {small.length > 0 ? (
        <div style={{ fontSize: 42, fontWeight: 500, letterSpacing: "-0.01em", opacity: 0.7 }}>
          {small.map((w, i) => (
            <CapWord key={i} w={w} last={i === small.length - 1} nextF={(small[i + 1] ?? big[0]).f} />
          ))}
        </div>
      ) : null}
      <div style={{ fontSize: bigSize, fontWeight: 700, letterSpacing: "-0.03em", marginTop: 4 }}>
        {big.map((w, i) => (
          <CapWord key={i} w={w} last={i === big.length - 1} nextF={(big[i + 1] ?? { f: chunk.to }).f} />
        ))}
      </div>
    </div>
  );
};

// ---------- Сборка ----------
const SCENES: React.FC<{ d: number }>[] = [SceneHook, SceneUpload, SceneTranscribe, SceneCut, SceneStyle, SceneResult, ScenePayoff, SceneProof, SceneCta];

export const HowToMin: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: PAPER, overflow: "hidden" }}>
      <Background />
      {SCENES.map((S, i) => (
        <Sequence key={i} from={SCENE_START[i]} durationInFrames={SCENE_END[i] - SCENE_START[i]}>
          <S d={SCENE_END[i] - SCENE_START[i]} />
        </Sequence>
      ))}
      <Captions />
      <Audio src={staticFile("howto/voice.wav")} volume={1} />
      <Audio src={staticFile("assets/music/uplifting-bass.mp3")} volume={0.06} />
      {SCENE_START.map((st, i) => (
        <Sequence key={`s${i}`} from={Math.max(0, st)}>
          <Audio src={staticFile(`assets/sfx/${i === 6 || i === 8 ? "glass-pop.mp3" : "swish.wav"}`)} volume={0.2} />
        </Sequence>
      ))}
      {[SCENE_START[1] + 62, SCENE_START[8] + 82].map((st, i) => (
        <Sequence key={`c${i}`} from={st}>
          <Audio src={staticFile("assets/sfx/click.wav")} volume={0.3} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
