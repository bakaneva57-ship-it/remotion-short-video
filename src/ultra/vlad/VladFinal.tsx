import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  interpolate,
  OffthreadVideo,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { linearBlur } from "@remotion/transitions/linear-blur";
import { zoomBlur } from "@remotion/transitions/zoom-blur";
import { filmBurn } from "@remotion/transitions/film-burn";
import { fade } from "@remotion/transitions/fade";
import { loadFont } from "@remotion/google-fonts/InterTight";
import wordsJson from "../../../public/vlad-ultra/final-words.json";
import planJson from "../../../public/vlad-ultra/insert-plan2.json";
import metaJson from "../../../public/vlad-ultra/final-cuts.json";
import facesJson from "../../../public/vlad-ultra/final-faces.json";

export const { fontFamily } = loadFont("normal", { weights: ["700", "800", "900"], subsets: ["cyrillic", "latin"] });

const FPS = 30;
export const VLAD_FINAL_FRAMES = Math.floor(metaJson.duration * FPS) - 3; // длина чистовой нарезки (scripts/make_vlad_cut.py)
export const LIME = "#C8FF3D";
export const INK = "#0C0C0E";
const DraftCtx = React.createContext(false); // черновик: без тяжёлых эффектов

// ---------- слова: исправления распознавания (правила пользователя) ----------
export type Word = { t: string; s: number; e: number; keep?: boolean };
const FIXES: [RegExp, string, boolean][] = [
  [/^еба?ш\S*$/i, "ЕБШ", true],            // название комьюнити пишем «ЕБШ»
  [/^тр[еэ]+ц\S*$|^тред\S*$/i, "Threads", true],
  [/^ни?чанг\S*$|^нячанг\S*$/i, "Нячанге", true],
  [/^данан$/i, "Дананг", true],
  [/^дананг/i, "Дананге", true],
  [/^вьетнам\S*$/i, "Вьетнаме", true],
  [/^москв\S*$/i, "Москве", true],
  [/^ко?м+ь?юни\S*$/i, "комьюнити", false],
  [/^4.?00$/, "400", false],
  [/^д2.?то$/i, "это", false],
  [/^две-то$/i, "это", false],
];
const FILLER = /^(э+|а+|м+|эм+|ну)$/i;
export const words: Word[] = [];
for (const w of wordsJson as { text: string; startMs: number; endMs: number }[]) {
  let t = w.text.trim();
  const bare = t.toLowerCase().replace(/[.,!?…\-—«»]+/g, "");
  if (FILLER.test(bare) || /^и-и|^э-э|^а-а/i.test(t)) continue; // «э-э», «и-и-и», «а-а» в подписи не попадают
  const punct = (t.match(/[.,!?…]+$/) ?? [""])[0].replace(/\.\.+/, ".");
  for (const [re, to, keep] of FIXES) {
    if (re.test(bare)) { t = to + punct; words.push({ t, s: w.startMs / 1000, e: w.endMs / 1000, keep }); t = ""; break; }
  }
  if (t) words.push({ t, s: w.startMs / 1000, e: w.endMs / 1000 });
}
export const timeOf = (re: RegExp, nth = 0) => {
  const hits = words.filter((w) => re.test(w.t.toLowerCase().replace(/[.,!?]/g, "")));
  return hits.length ? hits[Math.min(nth < 0 ? hits.length + nth : nth, hits.length - 1)].s : 0;
};

// ---------- вставки по плану (scripts/plan_inserts2.py) ----------
type Ins = { a: number; b: number; file: string; start: number; kind: string; word: string; src: string };
type Seg = { kind: "talk" | "ins"; a: number; b: number; ins?: Ins };
const ins: Ins[] = (planJson.inserts as { t: number; dur: number; file: string; inn: number; kind: string; word: string; src: string }[])
  .map((p) => ({ a: Math.round(p.t * FPS), b: Math.round((p.t + p.dur) * FPS), file: p.file, start: p.inn, kind: p.kind, word: p.word, src: p.src }))
  .filter((i) => i.b - i.a >= 36 && i.b <= VLAD_FINAL_FRAMES - 75)
  .sort((x, y) => x.a - y.a);
const segs: Seg[] = [];
let cur = 0;
for (const i of ins) {
  if (i.a > cur) segs.push({ kind: "talk", a: cur, b: i.a });
  segs.push({ kind: "ins", a: i.a, b: i.b, ins: i });
  cur = i.b;
}
if (cur < VLAD_FINAL_FRAMES) segs.push({ kind: "talk", a: cur, b: VLAD_FINAL_FRAMES });

// переходы: мягкое размытие только на каждой третьей смене, остальные почти склейки (правка «слишком много свайпов»)
const T_BLUR = 9;
const T_CUT = 4;
const kinds: ("blur" | "cut" | "hero")[] = segs.slice(0, -1).map((s, k) => {
  const h = [s.ins, segs[k + 1].ins].find((x) => x);
  if (h && /^2$/.test(h.word)) return "hero";
  return k % 3 === 1 ? "blur" : "cut";
});
const dur = (k: number) => (kinds[k] === "cut" ? T_CUT : T_BLUR);

// ---------- говорящий: приближение меняется на каждом разрезе (скрывает «прыжки») ----------
export const CUT_FRAMES = (metaJson.cuts as number[]).map((c) => Math.round(c * FPS));
const Talk: React.FC<{ from: number }> = ({ from }) => {
  const f = from + useCurrentFrame();
  const n = CUT_FRAMES.filter((c) => c <= f).length;
  const last = n ? CUT_FRAMES[n - 1] : 0;
  const base = [1.0, 1.13, 1.0, 1.2][n % 4];
  const z = base + 0.02 * Math.min(1, (f - last) / 90);
  return (
    <OffthreadVideo
      src={staticFile("vlad-ultra/final-cut.mp4")}
      startFrom={from}
      muted
      style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})`, transformOrigin: "50% 30%" }}
    />
  );
};

const Insert: React.FC<{ ins: Ins; len: number; shiftDown: number }> = ({ ins, len, shiftDown }) => {
  const frame = useCurrentFrame();
  const z = 1 + 0.07 * (frame / len);
  if (ins.kind === "video") {
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        <OffthreadVideo src={staticFile(`vlad-ultra/ins/${ins.file}`)} startFrom={Math.round(ins.start * FPS)} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${z})` }} />
      </AbsoluteFill>
    );
  }
  const shot = ins.file === "telegram.jpg";
  return (
    <AbsoluteFill style={{ background: shot ? "linear-gradient(160deg,#0b1220,#16243d)" : "#000" }}>
      {!shot ? (
        <Img src={staticFile(`vlad-ultra/ins/${ins.file}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "blur(36px) brightness(0.5)", transform: "scale(1.2)" }} />
      ) : null}
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", display: "flex", paddingTop: shot ? shiftDown : 0 }}>
        <Img
          src={staticFile(`vlad-ultra/ins/${ins.file}`)}
          style={{ width: shot ? 900 : 1000, maxHeight: 1500, objectFit: "contain", borderRadius: 40, boxShadow: "0 30px 80px rgba(0,0,0,0.55)", transform: `scale(${z}) rotate(${shot ? -2 : 0}deg)` }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- подписи: стоят на месте, не летят, всегда помещаются ----------
const STOP = new Set("это как что так вот там они его она для вы мы но же уже ещё все всё очень просто такие таких которые потому чтобы когда если было быть этим этого между будет были меня тебя нас нам вам".split(" "));
const bare = (s: string) => s.toLowerCase().replace(/[^a-zа-яё0-9]/gi, "");
export type Chunk = { words: Word[]; accent: number; start: number; end: number; text: string };
export const chunks: Chunk[] = [];
{
  let curW: Word[] = [];
  const len = (ws: Word[]) => ws.reduce((a, w) => a + w.t.length + 1, 0);
  const flush = () => {
    if (!curW.length) return;
    let accent = -1, best = 0;
    curW.forEach((w, i) => {
      const b = bare(w.t);
      const score = w.keep ? 15 : /\d/.test(b) ? 20 : b.length >= 5 && !STOP.has(b) ? b.length : 0;
      if (score > best) { best = score; accent = i; }
    });
    chunks.push({ words: curW, accent, start: curW[0].s, end: curW[curW.length - 1].e, text: curW.map((w) => w.t).join(" ") });
    curW = [];
  };
  words.forEach((w, i) => {
    const prev = words[i - 1];
    if (curW.length && prev && (w.s - prev.e > 0.45 || curW.length >= 4 || len(curW) + w.t.length > 26 || /[.?!…]$/.test(prev.t) || (/,$/.test(prev.t) && curW.length >= 2))) flush();
    curW.push(w);
  });
  flush();
}
const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const draft = React.useContext(DraftCtx);
  const t = frame / FPS;
  const i = chunks.findIndex((x, k) => t >= x.start - 0.05 && (!chunks[k + 1] || t < chunks[k + 1].start - 0.05) && t <= x.end + 0.35);
  if (i < 0) return null;
  const c = chunks[i];
  const op = Math.min(1, (t - (c.start - 0.05)) * 30);
  // кегль подбираем так, чтобы фраза гарантированно помещалась в 960 px
  const chars = c.text.length;
  const size = Math.max(40, Math.min(64, 860 / (chars * 0.56 + 1.2)));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1340, display: "flex", justifyContent: "center", opacity: op }}>
      <div
        style={{
          display: "flex", gap: size * 0.24, alignItems: "center", padding: "14px 28px 16px", borderRadius: 26,
          background: draft ? "rgba(12,12,14,0.82)" : "rgba(12,12,14,0.66)", backdropFilter: draft ? undefined : "blur(14px)",
          fontFamily, fontWeight: 800, fontSize: size, letterSpacing: -1.2, lineHeight: 1.1, color: "#fff", maxWidth: 1000, whiteSpace: "nowrap",
        }}
      >
        {c.words.map((w, k) => {
          const acc = k === c.accent;
          const txt = w.keep || /^[A-ZА-ЯЁ]{2,}/.test(w.t) ? w.t : w.t.toLowerCase();
          return (
            <span key={k} style={{ padding: acc ? "0 12px 2px" : 0, borderRadius: 12, background: acc ? LIME : "transparent", color: acc ? INK : "#fff" }}>
              {txt}
            </span>
          );
        })}
      </div>
    </div>
  );
};

// ---------- числа-герои: ставятся ниже/выше лица (по детектору лиц), над вставкой без лица стоят выше ----------
const faces = facesJson.faces as ({ top: number; bottom: number } | null)[];
const insideInsert = (t: number) => ins.find((i) => t >= i.a / FPS - 0.1 && t <= i.b / FPS + 0.1);
const faceBottom = (t0: number, t1: number) => {
  let b = 0;
  for (let k = Math.floor(t0 * facesJson.fps); k <= Math.ceil(t1 * facesJson.fps); k++) {
    const f = faces[Math.min(Math.max(k, 0), faces.length - 1)];
    if (f) b = Math.max(b, f.bottom);
  }
  return b;
};
const HEROES = [
  { t: timeOf(/^400$/), value: 400, label: "человек написали комментарии" },
  { t: timeOf(/^500$/), value: 500, label: "зашли в группу за 8 часов" },
  { t: timeOf(/^2$/, -1), value: 2000, label: "человек за 30 дней" },
].map((h) => {
  const over = insideInsert(h.t + 0.3);
  const fb = faceBottom(h.t - 0.2, h.t + 2.4);
  const y = over ? 250 : Math.min(1000, Math.max(560, fb * 1920 + 40)); // на вставке лица нет: число вверху; на Владе: под подбородком
  return { ...h, y, cap: over ? 360 : 300 };
});
const fmt = (n: number) => n.toLocaleString("ru-RU").replace(/ /g, " ");
const Heroes: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const h = HEROES.find((x) => t >= x.t - 0.05 && t < x.t + 2.6);
  if (!h) return null;
  const lt = Math.max(0, frame - Math.round(h.t * FPS));
  const e = spring({ frame: lt, fps, config: { damping: 14, stiffness: 150 } });
  const shown = Math.round(interpolate(lt, [0, 16], [0, h.value], { extrapolateRight: "clamp", easing: (x) => 1 - Math.pow(1 - x, 3) }));
  const out = interpolate(t, [h.t + 2.2, h.t + 2.6], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const text = fmt(shown);
  const size = Math.min(h.cap, 900 / (text.length * 0.64));
  return (
    <AbsoluteFill style={{ opacity: out, alignItems: "center", justifyContent: "flex-start", display: "flex" }}>
      <div style={{ marginTop: h.y, transform: `scale(${0.7 + 0.3 * e})`, opacity: Math.min(1, e * 1.5), textAlign: "center" }}>
        <div style={{ fontFamily, fontWeight: 900, fontSize: size, letterSpacing: -size * 0.04, color: "#fff", lineHeight: 0.95, textShadow: "0 10px 40px rgba(0,0,0,0.7)" }}>{text}</div>
        <div style={{ display: "inline-block", marginTop: 14, padding: "8px 24px 10px", borderRadius: 16, background: LIME, color: INK, fontFamily, fontWeight: 800, fontSize: 44, letterSpacing: -0.5 }}>{h.label}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- сборка ----------
export const VladFinal: React.FC<{ draft?: boolean }> = ({ draft = false }) => {
  const frame = useCurrentFrame();
  const endFade = interpolate(frame, [VLAD_FINAL_FRAMES - 14, VLAD_FINAL_FRAMES - 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const children: React.ReactNode[] = [];
  segs.forEach((s, k) => {
    const lead = k > 0 ? dur(k - 1) / 2 : 0;
    const tail = k < segs.length - 1 ? dur(k) / 2 : 0;
    const len = s.b - s.a + lead + tail;
    children.push(
      <TransitionSeries.Sequence key={`s${k}`} durationInFrames={len}>
        {s.kind === "talk" ? <Talk from={s.a - lead} /> : <Insert ins={s.ins!} len={len} shiftDown={s.ins!.file === "telegram.jpg" ? 260 : 0} />}
      </TransitionSeries.Sequence>,
    );
    if (k < segs.length - 1) {
      const kd = kinds[k];
      const pres = draft || kd === "cut" ? fade() : kd === "hero" ? zoomBlur({}) : k === 0 ? filmBurn({}) : linearBlur({ intensity: 0.4 });
      children.push(<TransitionSeries.Transition key={`t${k}`} presentation={pres as never} timing={linearTiming({ durationInFrames: dur(k) })} />);
    }
  });
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <DraftCtx.Provider value={draft}>
        <TransitionSeries>{children}</TransitionSeries>
        <Heroes />
        <Captions />
      </DraftCtx.Provider>
      <AbsoluteFill style={{ background: "#000", opacity: endFade }} />
      <Audio src={staticFile("vlad-ultra/final-voice.wav")} />
      <Audio
        src={staticFile("vlad-ultra/music-bed.wav")}
        volume={(f) => 0.7 * interpolate(f, [0, 40, VLAD_FINAL_FRAMES - 90, VLAD_FINAL_FRAMES - 1], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
      />
      {kinds.map((kd, k) => (kd === "cut" ? null : (
        <Sequence key={`w${k}`} from={Math.max(0, segs[k].b - 6)} durationInFrames={45} layout="none">
          <Audio src={staticFile(`assets/sfx/${k % 2 ? "text-whoosh-2" : "text-whoosh-1"}.mp3`)} volume={0.07} />
        </Sequence>
      )))}
      {HEROES.map((h, i) => (
        <Sequence key={`h${i}`} from={Math.round(h.t * FPS)} durationInFrames={60} layout="none">
          <Audio src={staticFile("assets/sfx/glass-pop.mp3")} volume={0.1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
