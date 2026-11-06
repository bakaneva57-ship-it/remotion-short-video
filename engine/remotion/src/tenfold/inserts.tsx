// Вставки «как Тенфолд» поверх окон-macOS: показывают, а не повторяют подпись (правило 5.11). Приёмы автора — knowledge/patterns/catalog.md
// (phone mockup, веер телефонов, before + after, крупная цифра-хук, chart grow, comment bubble). Все картинки — наша медиатека и наши ролики.
import React from "react";
import { Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

// секунда начала вставки: видео внутри вставки идёт с её начала (+ m.from), а не по общему времени ролика (ошибка до 6.11:
// клип показывал «секунду ролика + from» — на 66 с вставки шла 74-я секунда клипа)
const InsAt = React.createContext(0);

const ease = Easing.out(Easing.cubic);
export const YELLOW_INS = "#F6E47E";

export type Media = { src: string; video?: boolean; from?: number; label?: string; fit?: "contain" | "cover"; pos?: string };
export type Insert = {
  kind: "card" | "fan" | "beforeafter" | "number" | "chart" | "banned" | "comment" | "screen" | "full";
  from: number; to: number; top?: number; height?: number;
  media?: Media[]; value?: number; suffix?: string; caption?: string; points?: [string, number][]; text?: string;
};

const useIn = (from: number, frames = 7) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return interpolate(frame, [from * fps, from * fps + frames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
};

const Pic: React.FC<{ m: Media; style?: React.CSSProperties }> = ({ m, style }) => {
  const { fps } = useVideoConfig();
  const s: React.CSSProperties = { width: "100%", height: "100%", objectFit: m.fit ?? "cover", objectPosition: m.pos, display: "block",
    background: m.fit === "contain" ? "white" : undefined, ...style };
  const at = React.useContext(InsAt);
  return m.video ? (
    <Sequence from={Math.round(at * fps)} layout="none">
      <OffthreadVideo src={staticFile(m.src)} muted startFrom={Math.round((m.from ?? 0) * fps)} style={s} />
    </Sequence>
  ) : <Img src={staticFile(m.src)} style={s} />;
};

const frameStyle: React.CSSProperties = { borderRadius: 28, overflow: "hidden", border: "6px solid white", boxShadow: "0 18px 50px rgba(0,0,0,0.4)",
  background: "#111" };

// окно macOS с фото/видео (как окна автора, ≈ 84 % ширины): вертикальный ролик — по центру поверх размытой копии себя
const Card: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const p = useIn(ins.from);
  const m = (ins.media ?? [])[0];
  const h = ins.height ?? 560;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  // фото в окне медленно наезжает — не «зависает» (фото ≤ 2 с без движения — правило 28.10)
  const zoom = interpolate(frame, [ins.from * fps, ins.to * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 85, width: 910, top: ins.top ?? 1000, borderRadius: 22, overflow: "hidden", background: "#1B1B1A",
      boxShadow: "0 18px 50px rgba(0,0,0,0.45)", opacity: p, transform: `translateY(${(1 - p) * 26}px) scale(${0.92 + 0.08 * p})`, fontFamily: font }}>
      <div style={{ height: 44, display: "flex", alignItems: "center", gap: 10, padding: "0 18px", background: "#F2F2EF" }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((c) => <span key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />)}
        <span style={{ marginLeft: 14, fontSize: 22, fontWeight: 600, color: "#55554F" }}>{m?.label ?? ins.caption ?? ""}</span>
      </div>
      {ins.text ? (
        // окно-интерфейс: знак слева, крупная надпись печатается по буквам (Критик 6.11: «Opus 5.5 никто не видит»)
        <div style={{ height: h - 44, background: "#F0EEE6", display: "flex", alignItems: "center", gap: 36, padding: "0 56px" }}>
          {m && <div style={{ width: 210, height: 210, borderRadius: 30, overflow: "hidden", flex: "none", transform: `scale(${1 + 0.06 * zoom})` }}>
            <Pic m={{ ...m, fit: "cover" }} /></div>}
          <span style={{ fontSize: 132, fontWeight: 900, letterSpacing: "-0.05em", color: "#1F1F1D", whiteSpace: "nowrap" }}>
            {ins.text.slice(0, Math.max(0, Math.round(interpolate(frame, [(ins.from + 0.25) * fps, (ins.from + 1.4) * fps], [0, ins.text.length],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }))))}
            <span style={{ opacity: Math.floor(frame / 15) % 2 ? 0 : 1, fontWeight: 400 }}>|</span></span>
        </div>
      ) : (
      <div style={{ position: "relative", height: h - 44, overflow: "hidden" }}>
        {m && !m.fit && <Pic m={m} style={{ position: "absolute", inset: 0, filter: "blur(24px) brightness(0.55)", transform: "scale(1.2)" }} />}
        {/* fit "cover" — вертикальный клип заполняет окно своей главной полосой (pos), без размытых полей (Критик 6.11: «треть окна, дёшево») */}
        {m && <Pic m={{ ...m, fit: m.fit === "cover" ? "cover" : "contain" }} style={{ position: "absolute", inset: 0,
          background: m.fit === "contain" ? "white" : "transparent", transform: `scale(${1 + (m.video ? 0.04 : 0.08) * zoom})` }} />}
      </div>
      )}
    </div>
  );
};

// веер карточек: 3–5 роликов веером у груди, каждая следующая на 3 кадра позже
const Fan: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const items = ins.media ?? [];
  const h = ins.height ?? 520;
  const w = Math.max(300, Math.round(h * 0.6));
  const mid = (items.length - 1) / 2;
  const step = Math.min(w * 0.62, (1080 * 0.85 - w) / Math.max(items.length - 1, 1));  // веер не шире 85 % кадра: справа кнопки Reels (Критик 6.11)
  // низ крайней (повёрнутой) карточки — выше зоны кнопок Reels (80 % = 1536 px) с запасом: угол при повороте опускается на ≈ w/2·sin
  const tilt = (w / 2) * Math.sin((mid * 7 * Math.PI) / 180);
  const drift = interpolate(frame, [ins.from * fps, ins.to * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const top = Math.min(ins.top ?? 1120, 1500 - h - mid * 26 - tilt);
  return (
    <>
      {items.map((m, i) => {
        const p = interpolate(frame, [ins.from * fps + i * 3, ins.from * fps + i * 3 + 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
        const off = i - mid;
        return (
          <div key={i} style={{ position: "absolute", left: 540 - w / 2 + off * step * p, top: top + Math.abs(off) * 26, width: w, height: h,
            ...frameStyle, borderWidth: 5, opacity: p,
            // после входа карточки медленно «дышат» (наезд + покачивание) — веер из фото не стоит стоп-кадром (Критик 6.11)
            transform: `rotate(${off * 7 * p + Math.sin((frame - ins.from * fps) / 22 + i) * 1.2 * p}deg) scale(${(0.85 + 0.15 * p) * (1 + 0.035 * drift)})`,
            zIndex: 10 - Math.abs(off) }}>
            <Pic m={m} />
            {m.label && <span style={{ position: "absolute", left: 8, right: 8, bottom: 8, fontFamily: font, fontWeight: 800, fontSize: 22, color: "white",
              textShadow: "0 2px 6px rgba(0,0,0,.7)" }}>{m.label}</span>}
          </div>
        );
      })}
    </>
  );
};

// до / после: одно широкое окно, слева «его», справа «мой»; шторка открывает правую половину слева направо (before + after автора)
const BeforeAfter: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const p = useIn(ins.from);
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const sweep = interpolate(frame, [(ins.from + 0.4) * fps, (ins.from + 1.4) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const [a, b] = ins.media ?? [];
  const h = ins.height ?? 560;
  const lab: React.CSSProperties = { position: "absolute", top: 12, left: 12, fontFamily: font, fontWeight: 800, fontSize: 30, color: "#111",
    background: YELLOW_INS, padding: "4px 14px", borderRadius: 10 };
  return (
    <div style={{ position: "absolute", left: 85, width: 910, height: h, top: ins.top ?? 1000, display: "flex", borderRadius: 22, overflow: "hidden",
      background: "#1B1B1A", boxShadow: "0 18px 50px rgba(0,0,0,0.45)", opacity: p, transform: `translateY(${(1 - p) * 26}px)` }}>
      {[a, b].map((m, i) => m && (
        // обе половины видны с первого кадра (Критик 6.11: правая 0,4 с была чёрной); «после» отмечается ярлыком по шторке
        <div key={i} style={{ position: "relative", flex: 1, borderLeft: i ? "4px solid white" : undefined }}>
          <Pic m={m} />
          <span style={{ ...lab, opacity: i ? sweep : 1, transform: i ? `scale(${0.8 + 0.2 * sweep})` : undefined }}>{m.label ?? (i ? "после" : "до")}</span>
        </div>
      ))}
    </div>
  );
};

// крупная цифра-хук жёлтым (счётчик набегает за 0,8 с) + подпись мелко
const NumberHook: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = useIn(ins.from, 5);
  const k = interpolate(frame, [ins.from * fps, (ins.from + 0.8) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const v = Math.round((ins.value ?? 0) * k).toLocaleString("ru-RU");
  return (
    <div style={{ position: "absolute", top: ins.top ?? 120, width: "100%", textAlign: "center", fontFamily: font, opacity: p,
      filter: `blur(${(1 - p) * 8}px)`, textShadow: "0 4px 18px rgba(0,0,0,0.45)" }}>
      <div style={{ fontSize: 190, fontWeight: 900, letterSpacing: "-0.05em", color: YELLOW_INS, lineHeight: 1 }}>{v}{ins.suffix ?? ""}</div>
      {ins.caption && <div style={{ fontSize: 54, fontWeight: 800, color: "white", letterSpacing: "-0.03em" }}>{ins.caption}</div>}
    </div>
  );
};

// график просмотров: точки появляются по одной, линия рисуется (chart grow; падение — тоже)
const Chart: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = useIn(ins.from);
  const pts = ins.points ?? [];
  const max = Math.max(...pts.map(([, v]) => v), 1);
  const W = 860, H = 380;
  const draw = interpolate(frame, [(ins.from + 0.2) * fps, (ins.from + 1.6) * fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  // поля: подпись точки (34 px над ней) не срезается верхом плашки (Критик 6.11: «100K» срезано)
  const xy = pts.map(([, v], i) => [80 + (i * (W - 160)) / Math.max(pts.length - 1, 1), 76 + (1 - Math.log10(v + 1) / Math.log10(max + 1)) * (H - 140)]);
  const d = xy.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join(" ");
  return (
    <div style={{ position: "absolute", left: 110, top: ins.top ?? 1120, width: W, height: H, background: "rgba(18,18,18,0.92)", borderRadius: 24,
      opacity: p, transform: `translateY(${(1 - p) * 30}px)`, fontFamily: font, boxShadow: "0 18px 50px rgba(0,0,0,0.4)" }}>
      <svg width={W} height={H}>
        <path d={d} fill="none" stroke={YELLOW_INS} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" pathLength={1}
          strokeDasharray={1} strokeDashoffset={1 - draw} />
        {xy.map(([x, y], i) => draw >= i / Math.max(pts.length - 1, 1) && (
          <g key={i}>
            <circle cx={x} cy={y} r={11} fill={YELLOW_INS} />
            <text x={x} y={y - 22} fill="white" fontSize={34} fontWeight={800} textAnchor="middle">{pts[i][0]}</text>
          </g>
        ))}
      </svg>
      {ins.caption && <span style={{ position: "absolute", left: 24, bottom: 16, color: "#BDBDBD", fontSize: 26, fontWeight: 600 }}>{ins.caption}</span>}
    </div>
  );
};

// экран «аккаунт заблокирован» в эстетике приложения (кодом, без чужих логотипов)
const Banned: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const p = useIn(ins.from);
  return (
    <div style={{ position: "absolute", left: 160, width: 760, top: ins.top ?? 1120, background: "#FAFAF8", borderRadius: 28, padding: "36px 40px",
      fontFamily: font, textAlign: "center", opacity: p, transform: `translateY(${(1 - p) * 30}px) scale(${0.92 + 0.08 * p})`,
      boxShadow: "0 18px 50px rgba(0,0,0,0.4)" }}>
      <div style={{ fontSize: 86 }}>🔒</div>
      <div style={{ fontSize: 46, fontWeight: 900, color: "#1F1F1D", letterSpacing: "-0.03em" }}>{ins.text ?? "Аккаунт заблокирован"}</div>
      <div style={{ fontSize: 28, color: "#7A7A75", fontWeight: 600, marginTop: 10 }}>{ins.caption ?? ""}</div>
    </div>
  );
};

// пузырь комментария: поле ввода, слово печатается по буквам, сердечко (comment bubble автора)
const Comment: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = useIn(ins.from);
  const text = ins.text ?? "";
  const n = Math.floor(interpolate(frame, [(ins.from + 0.3) * fps, (ins.from + 0.3) * fps + text.length * 2], [0, text.length],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  return (
    <div style={{ position: "absolute", left: 120, width: 840, top: ins.top ?? 1240, background: "rgba(24,24,24,0.95)", borderRadius: 60,
      padding: "22px 30px", display: "flex", alignItems: "center", gap: 20, fontFamily: font, opacity: p,
      transform: `translateY(${(1 - p) * 30}px)`, boxShadow: "0 18px 50px rgba(0,0,0,0.4)" }}>
      <span style={{ width: 64, height: 64, borderRadius: 32, background: YELLOW_INS, flex: "none" }} />
      <span style={{ fontSize: 44, fontWeight: 800, color: "white", flex: 1 }}>{text.slice(0, n)}<span style={{ opacity: frame % 20 < 10 ? 1 : 0 }}>|</span></span>
      <span style={{ fontSize: 50, color: "#FF3B5C" }}>♥</span>
    </div>
  );
};

// экран: широкий скрин в окне macOS (как окна интерфейсов у автора), медленный наезд внутри — «живой» скрин
const Screen: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = useIn(ins.from);
  const m = (ins.media ?? [])[0];
  const zoom = interpolate(frame, [ins.from * fps, ins.to * fps], [1, 1.08], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 60, width: 960, top: ins.top ?? 1120, borderRadius: 22, overflow: "hidden", background: "#F2F2EF",
      boxShadow: "0 18px 50px rgba(0,0,0,0.4)", opacity: p, transform: `translateY(${(1 - p) * 26}px) scale(${0.92 + 0.08 * p})`, fontFamily: font }}>
      <div style={{ height: 46, display: "flex", alignItems: "center", gap: 10, padding: "0 18px", borderBottom: "1px solid #E2E2DD" }}>
        {["#FF5F57", "#FEBC2E", "#28C840"].map((c) => <span key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />)}
        <span style={{ marginLeft: 14, fontSize: 22, fontWeight: 600, color: "#55554F" }}>{ins.caption ?? ""}</span>
      </div>
      <div style={{ height: ins.height ?? 420, overflow: "hidden" }}>
        {m && <Pic m={m} style={{ objectFit: "cover", objectPosition: "left top", transform: `scale(${zoom})`, transformOrigin: "20% 20%" }} />}
      </div>
    </div>
  );
};

// на весь экран (6.11: «работу с ноутом на весь экран»): кадр перекрывает человека, входит из размытия за 6 кадров,
// медленно наезжает; подпись остаётся на своём месте поверх
const Full: React.FC<{ ins: Insert }> = ({ ins }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const m = (ins.media ?? [])[0];
  const p = useIn(ins.from, 6);
  const out = interpolate(frame, [ins.to * fps - 5, ins.to * fps], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const zoom = interpolate(frame, [ins.from * fps, ins.to * fps], [1.04, 1.12], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  if (!m) return null;
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", opacity: Math.min(p, out), filter: `blur(${(1 - p) * 14}px)` }}>
      <Pic m={m} style={{ transform: `scale(${zoom})` }} />
    </div>
  );
};

export const InsertView: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => (
  <InsAt.Provider value={ins.from}><InsertBody ins={ins} font={font} /></InsAt.Provider>
);

const InsertBody: React.FC<{ ins: Insert; font: string }> = ({ ins, font }) => {
  switch (ins.kind) {
    case "card": return <Card ins={ins} font={font} />;
    case "fan": return <Fan ins={ins} font={font} />;
    case "beforeafter": return <BeforeAfter ins={ins} font={font} />;
    case "number": return <NumberHook ins={ins} font={font} />;
    case "chart": return <Chart ins={ins} font={font} />;
    case "banned": return <Banned ins={ins} font={font} />;
    case "comment": return <Comment ins={ins} font={font} />;
    case "screen": return <Screen ins={ins} font={font} />;
    case "full": return <Full ins={ins} />;
  }
};
