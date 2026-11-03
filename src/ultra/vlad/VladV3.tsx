import React from "react";
import {
  AbsoluteFill, Audio, Img, interpolate, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig,
} from "remotion";
import planJson from "../../../public/vlad-ultra/insert-plan2.json";
import { chunks, CUT_FRAMES, fontFamily, INK, LIME, timeOf, VLAD_FINAL_FRAMES } from "./VladFinal";

const FPS = 30;
const OUTRO = 84;
export const VLAD_V3_FRAMES = VLAD_FINAL_FRAMES + OUTRO;
const TG = "#17212b";
const MUSIC = "assets/music/mixkit-135-mono.mp3"; // спокойный lo-fi, Mixkit #135, моно (в центре)
const DraftCtx = React.createContext(false);

// ---------- основа: говорящий, цвет выровнен (final-cut-g), приближение меняется на разрезах ----------
const zoomAt = (f: number) => {
  const n = CUT_FRAMES.filter((c) => c <= f).length;
  const last = n ? CUT_FRAMES[n - 1] : 0;
  return [1.0, 1.13, 1.0, 1.2][n % 4] + 0.02 * Math.min(1, (f - last) / 90);
};
const Talk: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <OffthreadVideo src={staticFile("vlad-ultra/final-cut-g.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoomAt(f)})`, transformOrigin: "50% 30%" }} />
  );
};

// ---------- объёмный мокап «старого айфона»: толщина, блик, наклоны в перспективе ----------
type Pose = { x: number; y: number; rot: number; rx: number; ry: number; h: number; dim: number };
const LAYOUTS: Record<string, Pose> = {
  straight: { x: 540, y: 800, rot: 0, rx: 5, ry: -12, h: 1250, dim: 0.5 },
  tilt: { x: 540, y: 800, rot: -7, rx: 4, ry: 16, h: 1250, dim: 0.5 },
  side: { x: 630, y: 790, rot: 8, rx: -3, ry: -20, h: 1200, dim: 0.42 },
  tilt2: { x: 520, y: 800, rot: 6, rx: -5, ry: 12, h: 1250, dim: 0.5 },
};
type LayoutName = keyof typeof LAYOUTS;
const Phone: React.FC<{ pose: Pose; tx: number; ty: number; extraRot: number; sway: number; children: React.ReactNode }> = ({ pose, tx, ty, extraRot, sway, children }) => {
  const { h, x, y, rot, rx, ry } = pose;
  const w = h * 0.474, side = w * 0.053, sw = w - side * 2, sh = sw * 1.775, top = h * 0.124;
  const R = w * 0.14;
  const layer = (z: number, bg: string, extra?: React.CSSProperties) => (
    <div key={z} style={{ position: "absolute", inset: 0, borderRadius: R, background: bg, transform: `translateZ(${z}px)`, ...extra }} />
  );
  return (
    <div style={{ position: "absolute", inset: 0, perspective: 2600, perspectiveOrigin: "50% 50%" }}>
      <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, transformStyle: "preserve-3d", transform: `translate(${tx}px,${ty}px) rotateY(${ry + sway}deg) rotateX(${rx - sway * 0.4}deg) rotate(${rot + extraRot}deg)` }}>
        {layer(-30, "#1b1c1f", { boxShadow: "0 60px 90px rgba(0,0,0,0.6)" })}
        {[-26, -22, -18, -14, -10, -6, -2].map((z) => layer(z, z % 8 ? "#52555c" : "#3d3f45"))}
        <div style={{ position: "absolute", left: -5, top: h * 0.2, width: 5, height: h * 0.045, background: "#6c6f76", borderRadius: 3, transform: "translateZ(-14px)" }} />
        <div style={{ position: "absolute", left: -5, top: h * 0.27, width: 5, height: h * 0.07, background: "#6c6f76", borderRadius: 3, transform: "translateZ(-14px)" }} />
        <div style={{ position: "absolute", right: -5, top: h * 0.22, width: 5, height: h * 0.07, background: "#6c6f76", borderRadius: 3, transform: "translateZ(-14px)" }} />
        <div style={{ position: "absolute", inset: 0, borderRadius: R, background: "linear-gradient(145deg,#e4e6ea 0%,#9a9ea6 35%,#4a4d53 100%)", padding: 4, transform: "translateZ(0px)" }}>
          <div style={{ position: "relative", width: "100%", height: "100%", borderRadius: w * 0.135, background: "#060607" }}>
            <div style={{ position: "absolute", left: "50%", top: h * 0.06, width: w * 0.17, height: w * 0.018, marginLeft: -w * 0.085, borderRadius: 10, background: "#1c1d20" }} />
            <div style={{ position: "absolute", left: "50%", top: h * 0.058, marginLeft: -w * 0.16, width: w * 0.03, height: w * 0.03, borderRadius: "50%", background: "#14161a" }} />
            <div style={{ position: "absolute", left: side - 4, top: top - 4, width: sw, height: sh, overflow: "hidden", background: "#000", borderRadius: 6 }}>
              {children}
              <div style={{ position: "absolute", inset: 0, pointerEvents: "none", background: `linear-gradient(${112 + sway * 3}deg, rgba(255,255,255,0.20) 0%, rgba(255,255,255,0.05) 30%, rgba(255,255,255,0) 42%)` }} />
            </div>
            <div style={{ position: "absolute", left: "50%", top: top - 4 + sh + (h - top - sh) / 2 - w * 0.06 - 4, marginLeft: -w * 0.06, width: w * 0.12, height: w * 0.12, borderRadius: "50%", border: `${Math.max(2, w * 0.006)}px solid #3a3c41`, background: "#0a0a0b" }} />
          </div>
        </div>
      </div>
    </div>
  );
};
const GRADE = "saturate(0.92) contrast(1.04)";

// ---------- что показывает экран ----------
const ClipScreen: React.FC<{ file: string; start: number }> = ({ file, start }) => (
  <OffthreadVideo src={staticFile(`vlad-ultra/ins2/${file}`)} startFrom={Math.round(start * FPS)} volume={0.05} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
);

// фото «листают свайпом»: выезжает следующее, кружок-палец ведёт его
const SwipeScreen: React.FC<{ photos: string[]; len: number }> = ({ photos, len }) => {
  const f = useCurrentFrame();
  const n = photos.length;
  const starts = n === 2 ? [len * 0.5] : [len * 0.36, len * 0.7];
  const ease = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);
  const pos = starts.reduce((a, s) => a + ease((f - s) / 9), 0);
  const finger = starts.reduce((a, s) => (f > s - 4 && f < s + 12 ? s : a), -1);
  return (
    <div style={{ position: "absolute", inset: 0, background: "#000" }}>
      {photos.map((p, i) => {
        const x = (i - pos) * 100;
        if (x < -110 || x > 110) return null;
        return <Img key={i} src={staticFile(`vlad-ultra/ins/${p}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: GRADE, transform: `translateX(${x}%) rotate(${x * 0.035}deg)`, boxShadow: "0 0 50px rgba(0,0,0,0.6)" }} />;
      })}
      {finger >= 0 ? (
        <div style={{ position: "absolute", left: `${64 - ease((f - finger) / 9) * 46}%`, top: "66%", width: 84, height: 84, marginLeft: -42, marginTop: -42, borderRadius: "50%", background: "rgba(255,255,255,0.32)", border: "3px solid rgba(255,255,255,0.85)" }} />
      ) : null}
    </div>
  );
};

const Avatar: React.FC<{ s: number; r?: number }> = ({ s, r = 0.22 }) => (
  <Img src={staticFile("vlad-ultra/ebashim-avatar.png")} style={{ width: s, height: s, borderRadius: s * r, objectFit: "cover" }} />
);
const COMMENTS = ["го!", "беру 🔥", "я в деле", "куда писать?", "когда вилла?", "переезжаем 🙌", "+1", "хочу к вам", "кто уже там?"];
// «400 комментариев»: сообщения быстро появляются снизу, сверху счётчик растёт
const ChatScreen: React.FC = () => {
  const f = useCurrentFrame();
  const count = Math.round(interpolate(f, [4, 50], [0, 400], { extrapolateRight: "clamp", extrapolateLeft: "clamp" }));
  const shown = COMMENTS.map((c, i) => ({ c, i, at: 6 + i * 5 })).filter((m) => f >= m.at);
  const last = shown.slice(-6);
  return (
    <div style={{ position: "absolute", inset: 0, background: TG, fontFamily }}>
      <div style={{ height: 120, background: "#1f2c3a", display: "flex", alignItems: "center", gap: 16, padding: "0 22px" }}>
        <Avatar s={64} />
        <div><div style={{ color: "#fff", fontSize: 34, fontWeight: 800 }}>Ebashim</div><div style={{ color: "#7f91a4", fontSize: 22, fontWeight: 700 }}>комментарии</div></div>
        <div style={{ marginLeft: "auto", background: LIME, color: INK, borderRadius: 18, padding: "4px 16px 6px", fontSize: 38, fontWeight: 900 }}>{count}</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 20, padding: "0 20px", display: "flex", flexDirection: "column", gap: 14 }}>
        {last.map((m) => {
          const e = Math.min(1, (f - m.at) / 5);
          return <div key={m.i} style={{ alignSelf: m.i % 2 ? "flex-end" : "flex-start", background: m.i % 2 ? "#2b5278" : "#182533", color: "#fff", borderRadius: 24, padding: "12px 24px 14px", fontSize: 36, fontWeight: 700, opacity: e, transform: `translateY(${(1 - e) * 30}px)` }}>{m.c}</div>;
        })}
      </div>
    </div>
  );
};
// «зашли в группу»: аватарка сообщества, число участников растёт
const GroupScreen: React.FC = () => {
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [6, 46], [0, 500], { extrapolateRight: "clamp", extrapolateLeft: "clamp", easing: (x) => 1 - Math.pow(1 - x, 3) }));
  return (
    <div style={{ position: "absolute", inset: 0, background: TG, fontFamily, display: "flex", flexDirection: "column", alignItems: "center", paddingTop: 90 }}>
      <Avatar s={210} r={0.24} />
      <div style={{ color: "#fff", fontSize: 58, fontWeight: 800, marginTop: 24 }}>Ebashim</div>
      <div style={{ color: LIME, fontSize: 200, fontWeight: 900, letterSpacing: -6, lineHeight: 1, marginTop: 30 }}>{n}</div>
      <div style={{ color: "#9fb2c4", fontSize: 36, fontWeight: 700 }}>участников</div>
      <div style={{ display: "flex", gap: 14, marginTop: 56 }}>
        {["видеочат", "звук", "поиск", "ещё"].map((t) => <div key={t} style={{ width: 108, height: 96, borderRadius: 22, background: "#22303f", color: "#5eb5f7", fontSize: 21, fontWeight: 700, display: "flex", alignItems: "flex-end", justifyContent: "center", paddingBottom: 12 }}>{t}</div>)}
      </div>
    </div>
  );
};
const ShotScreen: React.FC = () => (
  <div style={{ position: "absolute", inset: 0, background: TG, fontFamily, display: "flex", flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 34 }}>
    <Img src={staticFile("vlad-ultra/ins/telegram.jpg")} style={{ width: "100%", borderRadius: 18 }} />
    <div style={{ background: LIME, color: INK, borderRadius: 18, padding: "8px 26px 10px", fontSize: 44, fontWeight: 800 }}>@ebashim_v</div>
  </div>
);

// ---------- сессия: один телефон вылетает, внутри страницы меняются тапом ----------
type Plate = { a: number; len: number; kind: "clip" | "swipe" | "chat" | "group" | "shot" | "full" | "num"; file?: string; start?: number; photos?: string[]; layout?: LayoutName; value?: number };
type Session = { a: number; len: number; layout: LayoutName; dir: number; pages: Plate[] };
// откуда вылетает: справа, снизу, справа-сверху, снизу-слева, слева (пикселей смещения и доворот)
const DIRS = [
  { x: 1100, y: 0, r: 14 }, { x: 0, y: 1500, r: -8 }, { x: 1000, y: -500, r: 18 }, { x: -700, y: 1300, r: -12 }, { x: -1100, y: 100, r: -14 },
];
const OUTF = 8, TAP = 7;
const PageView: React.FC<{ p: Plate; len: number; first: boolean }> = ({ p, len, first }) => {
  const f = useCurrentFrame();
  const e = first ? 1 : Math.min(1, f / 8);
  const k = 1 - Math.pow(1 - e, 3);
  return (
    <div style={{ position: "absolute", inset: 0, opacity: k, transform: `translateY(${(1 - k) * 50}px) scale(${0.92 + 0.08 * k})` }}>
      {p.kind === "clip" ? <ClipScreen file={p.file!} start={p.start ?? 0} /> :
        p.kind === "swipe" ? <SwipeScreen photos={p.photos!} len={len} /> :
        p.kind === "chat" ? <ChatScreen /> :
        p.kind === "group" ? <GroupScreen /> : <ShotScreen />}
    </div>
  );
};
const SessionView: React.FC<{ s: Session }> = ({ s }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const L = LAYOUTS[s.layout];
  const D = DIRS[s.dir % DIRS.length];
  const inn = spring({ frame: f, fps, config: { damping: 11, stiffness: 320, mass: 0.55 } });
  const o = Math.max(0, f - (s.len - OUTF)) / OUTF;
  const oo = o * o;
  const starts = s.pages.map((p) => p.a - s.a);
  const idx = starts.reduce((n, st, i) => (f >= st ? i : n), 0);
  const sinceTap = f - starts[idx];
  const nudge = idx > 0 ? Math.max(0, 1 - sinceTap / 14) * Math.sin(sinceTap * 0.9) * 2.2 : 0;
  const tapLocal = starts.slice(1).find((st) => f >= st - TAP && f < st + 5);
  const dim = L.dim * Math.min(1, f / 6) * (1 - oo);
  const tx = (1 - inn) * D.x + oo * D.x * 0.9;
  const ty = (1 - inn) * D.y + oo * (D.y ? D.y * 0.9 : 500);
  const sway = Math.sin(f / 26) * 2.2;
  return (
    <>
      <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} />
      <Phone pose={L} tx={tx} ty={ty} extraRot={(1 - inn) * D.r + nudge} sway={sway}>
        {s.pages.map((p, i) => {
          const from = starts[i];
          const to = i + 1 < starts.length ? starts[i + 1] + 8 : s.len;
          if (f < from || f > to) return null;
          return (
            <Sequence key={i} from={from} durationInFrames={to - from} layout="none">
              <PageView p={p} len={to - from} first={i === 0} />
            </Sequence>
          );
        })}
        {tapLocal !== undefined ? (
          <div style={{ position: "absolute", left: "52%", top: "74%", width: 96, height: 96, marginLeft: -48, marginTop: -48, borderRadius: "50%", background: "rgba(255,255,255,0.35)", border: "3px solid rgba(255,255,255,0.9)", transform: `scale(${f < tapLocal ? 1.25 - 0.25 * ((f - (tapLocal - TAP)) / TAP) : 1 + (f - tapLocal) * 0.14})`, opacity: f < tapLocal ? 1 : 1 - (f - tapLocal) / 5 }} />
        ) : null}
      </Phone>
    </>
  );
};
const FullView: React.FC<{ p: Plate }> = ({ p }) => {
  const f = useCurrentFrame();
  const op = Math.min(1, f / 4) * (1 - Math.min(1, Math.max(0, (f - (p.len - 4)) / 4)));
  return <AbsoluteFill style={{ opacity: op }}><OffthreadVideo src={staticFile(`vlad-ultra/ins2/${p.file}`)} startFrom={Math.round((p.start ?? 0) * FPS)} volume={0.06} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1 + 0.06 * (f / p.len)})` }} /></AbsoluteFill>;
};

// «2 000»: сетка точек-людей заполняется вместе с числом
const NumberCard: React.FC<{ value: number; label: string; len: number }> = ({ value, label, len }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: f, fps, config: { damping: 14, stiffness: 150 } });
  const shown = Math.round(interpolate(f, [2, 30], [0, value], { extrapolateRight: "clamp", easing: (x) => 1 - Math.pow(1 - x, 3) }));
  const out = interpolate(f, [len - 6, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const cols = value > 1000 ? 50 : 25, cell = 900 / cols;
  const text = shown.toLocaleString("ru-RU").replace(/ /g, " ");
  return (
    <AbsoluteFill style={{ opacity: Math.min(1, f / 5) * out, background: "rgba(8,9,12,0.84)" }}>
      <div style={{ marginTop: 250, textAlign: "center", transform: `scale(${0.75 + 0.25 * e})` }}>
        <div style={{ fontFamily, fontWeight: 900, fontSize: 340, letterSpacing: -14, color: "#fff", lineHeight: 0.95 }}>{text}</div>
        <div style={{ display: "inline-block", marginTop: 14, padding: "8px 26px 10px", borderRadius: 18, background: LIME, color: INK, fontFamily, fontWeight: 800, fontSize: 48 }}>{label}</div>
      </div>
      <div style={{ position: "absolute", left: 90, top: 860, width: 900, display: "flex", flexWrap: "wrap" }}>
        {Array.from({ length: value }, (_, i) => <div key={i} style={{ width: cell, height: cell, display: "flex", alignItems: "center", justifyContent: "center" }}><div style={{ width: cell * 0.5, height: cell * 0.5, borderRadius: "50%", background: i < shown ? LIME : "rgba(255,255,255,0.14)" }} /></div>)}
      </div>
    </AbsoluteFill>
  );
};

// ---------- хук, плашка места, слово за Владом, подписи ----------
const Hook: React.FC<{ len: number }> = ({ len }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: f, fps, config: { damping: 16, stiffness: 200 } });
  const op = Math.min(1, e * 1.4) * interpolate(f, [len - 6, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1010, textAlign: "center", opacity: op, transform: `translateY(${(1 - e) * 40}px)` }}>
      <div style={{ fontFamily, fontWeight: 900, fontSize: 210, letterSpacing: -8, color: "#fff", lineHeight: 0.9, textShadow: "0 14px 50px rgba(0,0,0,0.65)" }}>ВЬЕТНАМ</div>
      <div style={{ display: "inline-block", marginTop: 10, padding: "6px 22px 8px", borderRadius: 16, background: LIME, color: INK, fontFamily, fontWeight: 800, fontSize: 44 }}>я здесь уже</div>
    </div>
  );
};
const PlacePill: React.FC<{ len: number; text: string }> = ({ len, text }) => {
  const f = useCurrentFrame();
  const op = Math.min(1, f / 5) * interpolate(f, [len - 6, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 48, top: 160, opacity: op, display: "flex", alignItems: "center", gap: 12, padding: "10px 24px 12px 18px", borderRadius: 999, background: "rgba(12,12,14,0.72)", fontFamily, fontWeight: 800, fontSize: 36, color: "#fff", letterSpacing: 1 }}>
      <svg width="30" height="40" viewBox="0 0 30 40"><path d="M15 0C6.7 0 0 6.7 0 15c0 11 15 25 15 25s15-14 15-25C30 6.7 23.3 0 15 0z" fill={LIME} /><circle cx="15" cy="15" r="6" fill={INK} /></svg>{text}
    </div>
  );
};
const BehindWord: React.FC<{ len: number }> = ({ len }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: f - 14, fps, config: { damping: 18, stiffness: 120 } });
  const out = interpolate(f, [len - 8, len], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ alignItems: "center", display: "flex", justifyContent: "flex-start", opacity: Math.min(1, e * 1.5) * out }}><div style={{ marginTop: 110, fontFamily, fontWeight: 900, fontSize: 440, letterSpacing: -17, lineHeight: 0.9, color: "#fff", textShadow: "0 20px 60px rgba(0,0,0,0.5)", transform: `scale(${1.25 - 0.25 * e})` }}>ЕБШ</div></AbsoluteFill>;
};
const PersonCut: React.FC<{ from: number }> = ({ from }) => {
  const f = from + useCurrentFrame();
  return <OffthreadVideo src={staticFile("vlad-ultra/ebsh-person.webm")} transparent muted style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoomAt(f)})`, transformOrigin: "50% 30%" }} />;
};

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const draft = React.useContext(DraftCtx);
  const t = frame / FPS;
  const i = chunks.findIndex((x, k) => t >= x.start - 0.05 && (!chunks[k + 1] || t < chunks[k + 1].start - 0.05) && t <= x.end + 0.35);
  if (i < 0) return null;
  const c = chunks[i];
  const cur = c.words.reduce((a, w, k) => (t >= w.s - 0.02 ? k : a), 0);
  const size = Math.max(40, Math.min(62, 860 / (c.text.length * 0.56 + 1.2)));
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1500, display: "flex", justifyContent: "center", opacity: Math.min(1, (t - (c.start - 0.05)) * 30) }}>
      <div style={{ display: "flex", gap: size * 0.24, padding: "14px 28px 16px", borderRadius: 26, background: draft ? "rgba(12,12,14,0.82)" : "rgba(12,12,14,0.68)", fontFamily, fontWeight: 800, fontSize: size, letterSpacing: -1.2, lineHeight: 1.1, whiteSpace: "nowrap" }}>
        {c.words.map((w, k) => <span key={k} style={{ color: k === cur ? LIME : "#fff" }}>{w.keep || /^[A-ZА-ЯЁ]{2,}/.test(w.t) ? w.t : w.t.toLowerCase()}</span>)}
      </div>
    </div>
  );
};

// ---------- общий вид: лёгкая виньетка, тёплый свет, зерно ----------
const Finish: React.FC = () => {
  const f = useCurrentFrame();
  const draft = React.useContext(DraftCtx);
  if (draft) return null;
  const j = (f % 3) * 97;
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 70% at 50% 40%, rgba(255,214,160,0.06), transparent 70%), radial-gradient(ellipse 100% 90% at 50% 50%, transparent 55%, rgba(0,0,0,0.28))", mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile("vlad-ultra/grain.png")})`, backgroundSize: "512px", backgroundPosition: `${j}px ${j * 1.7}px`, opacity: 0.07, mixBlendMode: "overlay" }} />
    </>
  );
};

const Outro: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: f - 6, fps, config: { damping: 15, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 50% at 50% 40%, #1b2310, #0C0C0E 70%)", opacity: Math.min(1, f / 8), alignItems: "center", justifyContent: "center", display: "flex", flexDirection: "column", fontFamily }}>
      <div style={{ transform: `scale(${0.8 + 0.2 * e})`, opacity: e, display: "flex", flexDirection: "column", alignItems: "center" }}>
        <Avatar s={300} r={0.24} />
        <div style={{ color: "#fff", fontSize: 150, fontWeight: 900, letterSpacing: -5, marginTop: 36 }}>ЕБШ</div>
        <div style={{ display: "flex", alignItems: "center", gap: 18, marginTop: 8, background: LIME, color: INK, borderRadius: 24, padding: "10px 34px 14px", fontSize: 72, fontWeight: 900 }}>
          <svg width="64" height="64" viewBox="0 0 24 24"><circle cx="12" cy="12" r="12" fill="#2AABEE" /><path d="M5.4 11.8l11.3-4.4c.5-.2 1 .1.8.9l-1.9 9c-.1.6-.5.8-1 .5l-2.9-2.1-1.4 1.4c-.2.2-.3.3-.6.3l.2-3 5.4-4.9c.2-.2 0-.3-.4-.1L8.2 13.4l-2.9-.9c-.6-.2-.6-.6.1-.7z" fill="#fff" /></svg>
          @ebashim_v
        </div>
        <div style={{ color: "#9aa3ad", fontSize: 46, fontWeight: 700, marginTop: 34 }}>ссылка в описании</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- план плашек из плана вставок ----------
const ins = planJson.inserts as { t: number; dur: number; file: string; inn: number; kind: string; word: string; src: string }[];
const EBSH_T = timeOf(/^ебашим|^ебш/i);
const T400 = timeOf(/^400$/), T500 = timeOf(/^500$/), T2000 = timeOf(/^2$/, -1), TVN = timeOf(/^вьетнаме/i), TDA = timeOf(/^дананг$/i);
const SWIPES: Record<string, string[]> = { IMG_8690: ["IMG_8690.jpg", "IMG_7074.jpg", "IMG_6887.jpg"] };
const FULL = new Set(["IMG_8197", "IMG_6890"]);
const cyc: LayoutName[] = ["straight", "tilt", "side", "tilt2"];
const plates: Plate[] = [];
{
  let k = 0, pool = 0;
  const seen = new Set<string>();
  const POOL = ["IMG_6537", "IMG_6282", "IMG_6257", "IMG_6510", "IMG_0596"];      // запас: ни одна вставка не повторяется
  for (const p of ins) {
    const a = Math.round(p.t * FPS), len = Math.round(p.dur * FPS);
    if (p.t < 11.5 || p.t > VLAD_FINAL_FRAMES / FPS - 3) continue;
    if (p.t + p.dur > EBSH_T - 0.6 && p.t < EBSH_T + 3.6) continue;           // окно слова «за Владом»
    if (Math.abs(p.t - T400) < 0.6) { plates.push({ a: Math.round((T400 - 0.15) * FPS), len: 78, kind: "chat", layout: cyc[k++ % 4] }); continue; }
    if (p.src === "telegram" && Math.abs(p.t - T500) < 1) { plates.push({ a: Math.round((T500 - 0.15) * FPS), len: 90, kind: "group", layout: "straight" }); continue; }
    if (p.src === "telegram") { plates.push({ a, len, kind: "shot", layout: cyc[k++ % 4] }); continue; }
    if (Math.abs(p.t - T2000) < 0.6) continue;                                 // «2 000» отдельной карточкой
    if (SWIPES[p.src]) { plates.push({ a, len: Math.max(len, 84), kind: "swipe", photos: SWIPES[p.src], layout: cyc[k++ % 4] }); continue; }
    if (p.kind === "image") continue;
    if (FULL.has(p.src)) { plates.push({ a, len, kind: "full", file: p.file.replace(/\.(mp4|jpg)$/, ".mp4"), start: p.inn }); continue; }
    if (seen.has(p.src) && pool < POOL.length) { const f = POOL[pool++]; plates.push({ a, len, kind: "clip", file: `${f}.mp4`, start: 1, layout: cyc[k++ % 4] }); continue; }
    seen.add(p.src);
    plates.push({ a, len, kind: "clip", file: p.file, start: p.inn, layout: cyc[k++ % 4] });
  }
}
// моменты, где телефон держать нельзя: карточка 2 000, «ЕБШ» за Владом, полноэкранные вставки
const blocks = () => [TWO_K.a, Math.round((EBSH_T - 0.6) * FPS), ...plates.filter((x) => x.kind === "full").map((x) => x.a)];
const GAP = 4 * FPS, MAXLEN = 18 * FPS;
// соседние телефонные плашки склеиваем в одну сессию: телефон один, страницы меняются тапом
const buildSessions = (list: Plate[]) => {
  const sessions: Session[] = [], others: Plate[] = [];
  let k = 0;
  for (const p of list) {
    if (p.kind === "full" || p.kind === "num") { others.push(p); continue; }
    const cur = sessions[sessions.length - 1];
    if (cur && p.a - (cur.a + cur.len) <= GAP && p.a + p.len - cur.a <= MAXLEN && !blocks().some((b) => b >= cur.a && b < p.a)) {
      cur.pages.push(p);
      cur.len = p.a + p.len - cur.a;
    } else {
      sessions.push({ a: p.a, len: p.len, layout: cyc[k % 4], dir: k++, pages: [p] });
    }
  }
  sessions.forEach((q) => { q.len = Math.max(q.len, 40); });
  return { sessions, others };
};
const TWO_K = { a: Math.round((T2000 - 0.15) * FPS), len: 90 };

export const VladV3: React.FC<{ draft?: boolean; num400?: "chat" | "dots" }> = ({ draft = false, num400 = "chat" }) => {
  const talkEnd = VLAD_FINAL_FRAMES;
  const list = num400 === "dots" ? plates.map((p) => (p.kind === "chat" ? ({ ...p, kind: "num", value: 400 } as Plate) : p)) : plates;
  const { sessions, others } = buildSessions(list);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <DraftCtx.Provider value={draft}>
        <Talk />
        <Sequence from={Math.round(67.6 * FPS)} durationInFrames={138} layout="none">
          <BehindWord len={Math.round((EBSH_T + 3.2 - 67.6) * FPS)} />
          <PersonCut from={Math.round(67.6 * FPS)} />
        </Sequence>
        {others.map((p, i) => (
          <Sequence key={`o${i}`} from={p.a} durationInFrames={p.len} layout="none">
            {p.kind === "full" ? <FullView p={p} /> : <NumberCard value={p.value!} label="человек написали комментарии" len={p.len} />}
          </Sequence>
        ))}
        {sessions.map((q, i) => (
          <Sequence key={`s${i}`} from={q.a} durationInFrames={q.len} layout="none"><SessionView s={q} /></Sequence>
        ))}
        <Sequence from={TWO_K.a} durationInFrames={TWO_K.len} layout="none"><NumberCard value={2000} label="человек за 30 дней" len={TWO_K.len} /></Sequence>
        <Sequence from={Math.round(TVN * FPS)} durationInFrames={54} layout="none"><Hook len={54} /></Sequence>
        <Sequence from={Math.round(TDA * FPS)} durationInFrames={66} layout="none"><PlacePill len={66} text="ДАНАНГ, ВЬЕТНАМ" /></Sequence>
        <Captions />
        <Finish />
        <Sequence from={talkEnd - 8} durationInFrames={OUTRO + 8} layout="none"><Outro /></Sequence>
      </DraftCtx.Provider>
      <Audio src={staticFile("vlad-ultra/final-voice.wav")} />
      <Audio src={staticFile(MUSIC)} volume={(f) => 0.037 * interpolate(f, [0, 40, VLAD_V3_FRAMES - 90, VLAD_V3_FRAMES - 1], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
    </AbsoluteFill>
  );
};
