// Нарезка в стиле «ЭТОТ» (knowledge/styles/etot-panfil.md): база (слайд сверху, спикер снизу), вставки на весь экран,
// субтитры в две строки: мелкая сверху, крупная узкая тёмно-красная под ней; перечисления — списком с цифрами 1-2-3.
// Plan собирает tools/etot_build.py (plan.json). textStyle: "korea" — KineticText/Onest/cream; "yujisi-future" — hard cut.
import React from "react";
import { loadFont as sofia } from "@remotion/google-fonts/SofiaSansExtraCondensed";
import { loadFont as montserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as playfair } from "@remotion/google-fonts/PlayfairDisplay";
import { loadFont as inter } from "@remotion/google-fonts/Inter";
import { loadFont as comfortaa } from "@remotion/google-fonts/Comfortaa";
import { loadFont as montAlt } from "@remotion/google-fonts/MontserratAlternates";
import { loadFont as pacifico } from "@remotion/google-fonts/Pacifico";
import { loadFont as onest } from "@remotion/google-fonts/Onest";
import { KineticText } from "../reel80/KineticText";
import { AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { UltraCaptions, type UltraTextPlan } from "./UltraCaptions";

const RED = "#8B1A1F";
const CREAM = "#F3EBDD";
const FPS = 30;
const FADE = 4; // кадров: переход база ↔ вставка; между встык стоящими вставками — чистая склейка без фейда
const SEAM = 3; // кадров: щель между вставками меньше этого считается стыком (защита от округления)
const SHADOW = "0 2px 10px rgba(0,0,0,0.75), 0 0 3px rgba(0,0,0,0.6)";
// «по 3-4 слова в предложении максимум, не переносить на 2 строки» (13.11): фраза делится на равные куски ≤ 4 слов,
// кусок показывается по своей доле времени фразы (доля по числу знаков — ближе к темпу речи).
export const phraseChunk = (text: string, k: number): string => {
  const w = text.split(/\s+/).filter(Boolean);
  if (w.length <= 4) return w.join(" ");
  const n = Math.ceil(w.length / 4), size = Math.ceil(w.length / n);
  const chunks: string[][] = [];
  for (let i = 0; i < w.length; i += size) chunks.push(w.slice(i, i + size));
  const lens = chunks.map((c) => c.join(" ").length), total = lens.reduce((a, b) => a + b, 0);
  let acc = 0;
  for (let i = 0; i < chunks.length; i++) { acc += lens[i] / total; if (k < acc) return chunks[i].join(" "); }
  return chunks[chunks.length - 1].join(" ");
};
type Cap = { from: number; to: number; small: string; big: string; key?: boolean; mode?: "list"; list?: number; item?: number };
type Ins = { from: number; to: number; src: string; trimIn?: number; noCap?: boolean };  // noCap: у вставки свои надписи — нашу подпись прячем (текст не на текст, 11.11)
// стиль ЮДЖИСИ (knowledge/styles/yujisi.md): одно слово на экране; наклейки-картинки в % кадра, жёсткое появление
type Word = { w: string; from: number; to: number };
type Sticker = { src: string; from: number; to: number; x: number; y: number; w: number; h?: number; video?: boolean; label?: string; full?: boolean; zoom?: number; soft?: boolean };  // zoom: обрезать вшитые полосы у видео во весь кадр (16.11, rule:0163)
// 19.11 Spoteeq v8: плашка-окно (закруглённое, с тенью) с кадром из видео поверх ролика; crop = [x, y, w, h] в пикселях исходника 1080x1920
type Plate = { src: string; from: number; to: number; x: number; y: number; w: number; crop: [number, number, number, number] };
type Promo = { text: string; from: number; to: number; top?: number };
const PlateView: React.FC<{ k: Plate; t: number }> = ({ k, t }) => {
  const [cx, cy, cw, ch] = k.crop, sc = k.w / cw, e = Math.min(1, (t - k.from) / 0.18);
  return (
    <div style={{ position: "absolute", left: k.x, top: k.y, width: k.w, height: ch * sc, borderRadius: 40, overflow: "hidden", boxShadow: "0 14px 40px rgba(0,0,0,0.5), 0 2px 8px rgba(0,0,0,0.4)", opacity: e, transform: `scale(${0.92 + 0.08 * e})` }}>
      <OffthreadVideo src={staticFile(k.src)} muted style={{ position: "absolute", width: 1080 * sc, height: 1920 * sc, left: -cx * sc, top: -cy * sc }} />
    </div>
  );
};
const PromoView: React.FC<{ k: Promo; t: number }> = ({ k, t }) => {
  const e = Math.min(1, (t - k.from) / 0.15, (k.to - t) / 0.15);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: k.top ?? 300, display: "flex", justifyContent: "center", opacity: Math.max(0, e), transform: `translateY(${(1 - Math.max(0, e)) * -14}px)` }}>
      <div style={{ padding: "16px 44px 22px", borderRadius: 36, background: "rgba(0,0,0,0.6)", fontFamily: "UltraAnticva", fontSize: 76, lineHeight: 1, color: "#E8E4AD", letterSpacing: -1, textShadow: "0 2px 8px rgba(0,0,0,.55)", whiteSpace: "nowrap" }}>{k.text.split(/(\d+)/).map((x, i) => (i % 2 ? <span key={i} style={{ fontFamily: "Helvetica Neue, Arial, sans-serif", fontWeight: 700, fontSize: 68 }}>{x}</span> : x))}</div>
    </div>
  );
};
type ListItem = { n: number; from: number; label: string };
type List = { from: number; to: number; items: ListItem[] };
export type EtotPlan = { video: string; duration: number; captions: Cap[]; inserts: Ins[]; lists?: List[]; capY: number; capYIns?: number; smallSize?: number; capFont?: "inter" | "montserrat" | "playfair" | "comfortaa" | "montalt" | "pacifico"; bigScale?: number; capBack?: "blur" | "dark"; title?: { text: string; to: number; style?: "serif" | "serif-center"; sub?: string; size?: number }; capMode?: "word" | "phrase-small" | "ultra"; ultra?: UltraTextPlan; ultraTopSource?: number; capX?: number; wordSmear?: boolean; wordPop?: boolean; zooms?: { from: number; to: number; scale: number }[]; words?: Word[]; stickers?: Sticker[]; nums?: { n: number; from: number; to: number }[]; outro?: { text: string; from: number; cover?: string }; music?: { src: string; volume: number }; plates?: Plate[]; promo?: Promo; sfx?: { src: string; from: number; volume: number }[]; textStyle?: "korea" | "yujisi-future" };
export const etotFrames = (p: EtotPlan) => Math.round(p.duration * FPS);

type Slot = Ins & { s: number; e: number; fadeIn: boolean; fadeOut: boolean };
// Кадровые границы вставок: соседние встык (щель ≤ SEAM) получают общую границу и не фейдятся друг в друга,
// иначе у каждой своё затухание, и база просвечивает между ними («мигание» 9.11).
const slots = (ins: Ins[], total: number): Slot[] => {
  const a = [...ins].sort((x, y) => x.from - y.from).map((i) => ({ ...i, s: Math.round(i.from * FPS), e: Math.round(i.to * FPS), fadeIn: true, fadeOut: true }));
  a.forEach((x, k) => {
    const n = a[k + 1];
    if (n && n.s - x.e <= SEAM) {
      x.e = n.s;
      x.fadeOut = false;
      n.fadeIn = false;
    }
    if (total - x.e <= SEAM) {
      x.e = total;
      x.fadeOut = false;
    }
  });
  return a.filter((x) => x.e > x.s);
};

const Insert: React.FC<{ src: string; d: number; trimIn: number; fadeIn: boolean; fadeOut: boolean }> = ({ src, d, trimIn, fadeIn, fadeOut }) => {
  const f = useCurrentFrame(); // кадр внутри вставки (внутри Sequence), поэтому отдельный компонент
  const op = Math.min(fadeIn ? interpolate(f, [0, FADE], [0, 1], { extrapolateRight: "clamp" }) : 1, fadeOut ? interpolate(f, [d - FADE, d], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1);
  return (
    <AbsoluteFill style={{ opacity: op }}>
      <OffthreadVideo src={staticFile(src)} muted startFrom={Math.round(trimIn * FPS)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const Num: React.FC<{ n: number; size: number; font: string }> = ({ n, size, font }) => (
  <div style={{ width: size, height: size, borderRadius: size, background: RED, border: `${Math.round(size * 0.07)}px solid ${CREAM}`, boxShadow: "0 2px 10px rgba(0,0,0,0.45)", display: "flex", alignItems: "center", justifyContent: "center", flexShrink: 0, fontFamily: font, fontWeight: 800, fontSize: size * 0.72, lineHeight: 1, color: CREAM }}>{n}</div>
);

// Перечисление: пункты сверху вниз, каждый появляется на своём слове и держится до конца списка; текущий — крупно красным.
const ListBlock: React.FC<{ list: List; cap?: Cap; t: number; big: string; small: string; sm: number; scale: number }> = ({ list, cap, t, big, small, sm, scale }) => {
  const shown = list.items.filter((i) => t >= i.from).slice(-5);
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
      {shown.map((it, k) => {
        const cur = k === shown.length - 1;
        const pop = interpolate(t, [it.from, it.from + 0.14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
        const txt = cur && cap?.mode === "list" && cap.item === it.n ? cap.big : it.label;
        const bigSize = Math.min(120, 900 / Math.max(6, txt.length * 0.42)) * scale;
        return (
          <div key={it.n} style={{ display: "flex", alignItems: "center", gap: 18, opacity: pop, transform: `translateX(${(1 - pop) * -24}px)` }}>
            <Num n={it.n} size={cur ? 74 : 54} font={big} />
            {cur ? (
              <div style={{ fontFamily: big, fontWeight: 800, fontSize: bigSize, lineHeight: 1, color: RED, whiteSpace: "nowrap", WebkitTextStroke: `7px ${CREAM}`, paintOrder: "stroke fill", textShadow: "0 0 14px rgba(243,235,221,0.95)" }}>{txt}</div>
            ) : (
              <div style={{ fontFamily: small, fontWeight: 600, fontSize: sm, lineHeight: 1.15, color: "#FFFFFF", textShadow: SHADOW }}>{txt}</div>
            )}
          </div>
        );
      })}
    </div>
  );
};

export const EtotClip: React.FC<{ plan: EtotPlan }> = ({ plan }) => {
  const [big] = React.useState(() => sofia("normal", { weights: ["800"], subsets: ["latin", "cyrillic"] }).fontFamily);
  const [small] = React.useState(() => montserrat("normal", { weights: ["500", "600"], subsets: ["latin", "cyrillic"] }).fontFamily);
  const [serif] = React.useState(() => playfair("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] }).fontFamily);
  React.useState(() => playfair("italic", { weights: ["400"], subsets: ["latin", "cyrillic"] }));
  const [grot] = React.useState(() => inter("normal", { weights: ["400", "700"], subsets: ["latin", "cyrillic"] }).fontFamily);
  // 20.11 «шрифт более девчачий»: кандидаты с листа шрифтов (загружаются только когда выбраны)
  const [girly] = React.useState(() => plan.capFont === "comfortaa" ? comfortaa("normal", { weights: ["700"], subsets: ["latin", "cyrillic"] }).fontFamily : plan.capFont === "montalt" ? montAlt("normal", { weights: ["700"], subsets: ["latin", "cyrillic"] }).fontFamily : plan.capFont === "pacifico" ? pacifico("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] }).fontFamily : "");
  // 25.11 textStyle="korea": Onest — шрифт стиля $80 Edit/Корея (KineticText)
  const [onestFont] = React.useState(() => plan.textStyle === "korea" ? onest("normal", { weights: ["400", "500", "700"], subsets: ["latin", "cyrillic"] }).fontFamily : "");
  const capF = girly || (plan.capFont === "montserrat" ? small : plan.capFont === "playfair" ? serif : grot);  // её выбор в Студии (t-caption-size-ui)
  // 25.11 textStyle="korea": группируем слова в фразы (small+big) для KineticText по правилам buildPhrases
  const koreaPhrases = React.useMemo(() => {
    if (plan.textStyle !== "korea" || !plan.words?.length) return [];
    const ws = plan.words;
    const groups: Word[][] = [];
    let cur: Word[] = [];
    for (const w of ws) {
      const prev = cur[cur.length - 1];
      const next = prev !== undefined && (
        cur.length >= 6 ||
        (w.from - prev.to > 0.5) ||
        /[.?!…]$/.test(prev.w.trim()) ||
        (/[,;:—]$/.test(prev.w.trim()) && cur.length >= 3)
      );
      if (next) { groups.push(cur); cur = []; }
      cur.push(w);
    }
    if (cur.length > 0) groups.push(cur);
    return groups.map((g, i) => {
      const sc = g.length <= 2 ? 0 : Math.floor(g.length / 2);
      const startMs = g[0].from * 1000;
      const lastMs = g[g.length - 1].to * 1000 + 400;
      const nxt = i + 1 < groups.length ? groups[i + 1] : null;
      const endMs = nxt ? Math.min(lastMs, nxt[0].from * 1000 + 150) : lastMs;
      return {
        startMs, endMs: Math.max(endMs, startMs + 400),
        small: g.slice(0, sc).map((w) => ({ text: w.w, fromMs: w.from * 1000, toMs: w.to * 1000 })),
        big: g.slice(sc).map((w) => ({ text: w.w, fromMs: w.from * 1000, toMs: w.to * 1000 })),
      };
    });
  }, [plan.textStyle, plan.words]);
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const word = plan.capMode === "word" ? plan.words?.find((x) => t >= x.from && t < x.to) : undefined;
  const ins = React.useMemo(() => slots(plan.inserts, etotFrames(plan)), [plan]);
  const quiet = plan.inserts.some((i) => i.noCap && t >= i.from && t < i.to);
  const cap0 = quiet ? undefined : plan.captions.find((c) => t >= c.from && t < c.to);
  // её правка 12.11 «не надо два раза "читай описание"»: на этих словах подписью служит сама плашка концовки (rule:0161 не нарушается)
  const sameAsOutro = (c: typeof cap0) => !!c && !!plan.outro && !plan.outro.cover && t >= plan.outro.from && /описан/i.test(`${c.small ?? ""} ${c.big}`);
  const cap = sameAsOutro(cap0) ? undefined : cap0;
  const list = plan.lists?.find((l) => t >= l.from && t < l.to);
  const pop = cap ? interpolate(t, [cap.from, cap.from + 0.14], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 0;
  const onIns = ins.some((i) => frame >= i.s && frame < i.e);
  const sm = plan.smallSize ?? 40;
  const outroCover = !!plan.outro?.cover && t >= plan.outro.from;
  // в концовке с обложкой подпись уходит под карточку; в концовке «читай описание» подпись не прыгает (надпись со стрелкой ниже неё)
  const outroDown = !!plan.outro && !plan.outro.cover && t >= plan.outro.from;
  // её ответ 12.11: «текст вообще нигде и никогда не должен заходить на другой текст» — в концовке подпись над «читай описание»
  const top = `${(outroCover ? 0.72 : outroDown ? Math.min(plan.capY, 0.45) : onIns ? plan.capYIns ?? plan.capY : plan.capY) * 100}%`;
  const size = cap ? Math.min(150, 1000 / Math.max(6, cap.big.length * 0.42)) * (plan.bigScale ?? 1) : 0;
  return (
    <AbsoluteFill style={{ background: "black" }}>
      {(() => {
        // реф-3: пробивка зумом — кадр крупнее, темнее и бледнее, вход и выход жёсткие
        const z = plan.zooms?.find((x) => t >= x.from && t < x.to);
        return <OffthreadVideo src={staticFile(plan.video)} style={z ? { transform: `scale(${z.scale})`, transformOrigin: "50% 35%", filter: "saturate(0.65) brightness(0.88)" } : undefined} />;
      })()}
      {plan.music && <Audio src={staticFile(plan.music.src)} volume={(f) => plan.music!.volume * interpolate(f, [0, 20, etotFrames(plan) - 20, etotFrames(plan)], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />}
      {plan.sfx?.map((x, n) => <Sequence key={n} from={Math.round(x.from * fps)} layout="none"><Audio src={staticFile(x.src)} volume={x.volume} /></Sequence>)}
      {plan.plates?.filter((k) => t >= k.from && t < k.to).map((k) => <Sequence key={k.src + k.from} from={Math.round(k.from * fps)} durationInFrames={Math.max(1, Math.round((k.to - k.from) * fps))} layout="none"><PlateView k={k} t={t} /></Sequence>)}
      {plan.promo && t >= plan.promo.from && t < plan.promo.to && <PromoView k={plan.promo} t={t} />}
      {ins.map((i) => (
        <Sequence key={i.src + i.s} from={i.s} durationInFrames={i.e - i.s}>
          <Insert src={i.src} d={i.e - i.s} trimIn={i.trimIn ?? 0} fadeIn={i.fadeIn} fadeOut={i.fadeOut} />
        </Sequence>
      ))}
      {plan.outro && t >= plan.outro.from && (
        <AbsoluteFill style={{ opacity: interpolate(t, [plan.outro.from, plan.outro.from + 0.4], [0, 1], { extrapolateRight: "clamp" }) }}>
          <AbsoluteFill style={{ background: "rgba(0,0,0,0.45)", backdropFilter: "blur(26px)", WebkitBackdropFilter: "blur(26px)" }} />
          {plan.outro.cover ? <OutroCover cover={plan.outro.cover} text={plan.outro.text} t={t - plan.outro.from} font={small} /> : <OutroDown text={plan.outro.text} t={t - plan.outro.from} font={small} />}
        </AbsoluteFill>
      )}
      {plan.nums?.filter((x) => t >= x.from && t < x.to).map((x) => <NumBadge key={x.n} n={x.n} t={t - x.from} d={x.to - x.from} font={serif} top={plan.capY} />)}
      {plan.stickers?.filter((k) => t >= k.from && t < k.to).map((k) => k.video ? (
        <Sequence key={k.src + k.from} from={Math.round(k.from * fps)} durationInFrames={Math.max(1, Math.round((k.to - k.from) * fps))} layout="none">
          <StickerView k={k} serif={serif} t={t} />
        </Sequence>
      ) : <StickerView key={k.src + k.from} k={k} serif={serif} t={t} />)}
      {plan.title && t < plan.title.to && (plan.title.style === "serif-center" ? <SerifCenterTitle text={plan.title.text} t={t} serif={serif} /> : plan.title.style === "serif" ? <SerifTitle text={plan.title.text} sub={plan.title.sub} serif={serif} grot={grot} size={plan.title.size} /> : <Title text={plan.title.text} to={plan.title.to} t={t} font={big} />)}
      {/* её правка 15.11 («Жестокость»): белые слова сливаются → постоянное затемнение низа под подписями (capBack в режиме word) */}
      {plan.capMode === "word" && plan.capBack && (
        <AbsoluteFill style={{ pointerEvents: "none", background: `linear-gradient(to bottom, transparent ${Math.max(0, plan.capY * 100 - 14)}%, rgba(0,0,0,${plan.capBack === "dark" ? 0.6 : 0.45}) ${plan.capY * 100 + 4}%, rgba(0,0,0,${plan.capBack === "dark" ? 0.6 : 0.45}) 100%)` }} />
      )}
      {plan.capMode === "word" && word && !plan.textStyle && !(plan.outro && t >= plan.outro.from) && (
        <div style={plan.capX !== undefined
          ? { position: "absolute", left: `${plan.capX * 100}%`, whiteSpace: "nowrap", top: `${plan.capY * 100}%`, textAlign: "left", fontFamily: capF, fontWeight: 600, fontSize: plan.smallSize ?? 45, color: "#FFFFFF", textShadow: "0 2px 8px rgba(0,0,0,0.55)",
              // реф-3: горизонтальная смазка слова 2 кадра на входе
              ...(plan.wordSmear ? { filter: `blur(${interpolate(t - word.from, [0, 2 / FPS], [6, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}px)`, transform: `translateX(${interpolate(t - word.from, [0, 2 / FPS], [-18, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}px)` } : {}) }
          : { position: "absolute", left: 60, right: 60, top: `${plan.capY * 100}%`, textAlign: "center", fontFamily: capF, fontWeight: 700, fontSize: (plan.smallSize ?? 45) * 1.6, color: "#FFFFFF", textShadow: "0 2px 8px rgba(0,0,0,0.45)",
              // 20.11 «прикольное появление»: слово выскакивает с отскоком (0,55 → 1,2 → 1) и лёгким наклоном
              ...(plan.wordPop ? { transform: `scale(${interpolate(t - word.from, [0, 0.07, 0.15], [0.55, 1.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}) rotate(${interpolate(t - word.from, [0, 0.07, 0.15], [(word.from * 37) % 2 < 1 ? -4 : 4, 0, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}deg)`, opacity: interpolate(t - word.from, [0, 0.03], [0.2, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) } : {}) }}>{word.w}</div>
      )}
      {/* 25.11 textStyle="yujisi-future": то же слово-за-словом, но wordPop принудительно отключён (hard cut как tf-yujisi-future) */}
      {plan.capMode === "word" && word && plan.textStyle === "yujisi-future" && !(plan.outro && t >= plan.outro.from) && (
        <div style={plan.capX !== undefined
          ? { position: "absolute", left: `${plan.capX * 100}%`, whiteSpace: "nowrap", top: `${plan.capY * 100}%`, textAlign: "left", fontFamily: capF, fontWeight: 600, fontSize: plan.smallSize ?? 45, color: "#FFFFFF", textShadow: "0 2px 8px rgba(0,0,0,0.55)" }
          : { position: "absolute", left: 60, right: 60, top: `${plan.capY * 100}%`, textAlign: "center", fontFamily: capF, fontWeight: 700, fontSize: (plan.smallSize ?? 45) * 1.6, color: "#FFFFFF", textShadow: "0 2px 8px rgba(0,0,0,0.45)" }}>{word.w}</div>
      )}
      {/* 25.11 textStyle="korea": KineticText (Onest, кремовый, spring-анимация, два уровня) */}
      {plan.textStyle === "korea" && koreaPhrases.length > 0 && !(plan.outro && t >= plan.outro.from) && (
        <AbsoluteFill style={{ pointerEvents: "none", "--r80-font": onestFont, "--r80-text": "#f6ead7", "--r80-text-active": "#fffaf0", "--r80-glow": "255, 214, 160" } as React.CSSProperties}>
          <KineticText phrases={koreaPhrases} top={plan.capY ? plan.capY * 1920 : 940} />
        </AbsoluteFill>
      )}
      {plan.capMode === "ultra" && plan.ultra && (() => {
        // 16.11 её правка «Дананг»: на исходнике фразы выше (ultraTopSource), на вставках во весь кадр — как было (0,68);
        // с capBack под строкой фраз — затемнение, сверху или снизу, где сейчас строка
        const onFull = (plan.stickers ?? []).some((k) => k.full && t >= k.from && t < k.to);
        const topAccent = plan.ultra.accents.some((x) => (x.top ?? 1) < 0.3 && t >= x.from && t < x.to);  // заголовок-акцент сверху — фразы внизу
        const top = !onFull && !topAccent && plan.ultraTopSource !== undefined ? plan.ultraTopSource : 0.68;
        const a = plan.capBack === "dark" ? 0.55 : 0.4;
        const shade = !plan.capBack ? null : top < 0.5
          ? `linear-gradient(to bottom, rgba(0,0,0,${a}) 0%, rgba(0,0,0,${a}) ${top * 100 + 6}%, transparent ${top * 100 + 16}%)`
          : `linear-gradient(to bottom, transparent ${top * 100 - 14}%, rgba(0,0,0,${a}) ${top * 100 + 4}%, rgba(0,0,0,${a}) 100%)`;
        return <>{shade && <AbsoluteFill style={{ pointerEvents: "none", background: shade }} />}<UltraCaptions plan={plan.ultra} top={top} /></>;
      })()}
      {plan.capMode !== "ultra" && plan.ultra?.accents.length ? <UltraCaptions plan={plan.ultra} accentsOnly /> : null}
      {plan.capMode === "phrase-small" && cap && !(plan.outro && t >= plan.outro.from) && !(plan.title && t < plan.title.to) && (
        <div style={{ position: "absolute", left: 40, right: 40, top: `${plan.capY * 100}%`, textAlign: "center", whiteSpace: "nowrap", fontFamily: capF, fontWeight: 500, fontSize: plan.smallSize ?? 40, lineHeight: 1.2, color: "#FFFFFF", textShadow: "0 1px 6px rgba(0,0,0,0.7)" }}>
          {phraseChunk(`${cap.small ?? ""} ${cap.big}`.trim().toLowerCase().replace(/[.,!?:;«»"—]/g, ""), (t - cap.from) / Math.max(0.01, cap.to - cap.from))}
        </div>
      )}
      {plan.capMode ? null : list ? (
        <div style={{ position: "absolute", left: 56, right: 56, top }}>
          <ListBlock list={list} cap={cap} t={t} big={big} small={small} sm={sm} scale={plan.bigScale ?? 1} />
        </div>
      ) : (
        cap && (
          <div style={{ position: "absolute", left: 60, right: 136, top, textAlign: "right", opacity: pop, transform: `translateY(${(1 - pop) * 14}px)` }}>
            <div style={plan.capBack ? { display: "inline-block", padding: "14px 30px 18px", borderRadius: 28, background: plan.capBack === "dark" ? "rgba(0,0,0,0.62)" : "rgba(0,0,0,0.5)", backdropFilter: plan.capBack === "blur" ? "blur(22px)" : undefined, WebkitBackdropFilter: plan.capBack === "blur" ? "blur(22px)" : undefined } : undefined}>
            {cap.key === false ? (
              <div style={{ fontFamily: small, fontWeight: 500, fontSize: sm * 1.1, lineHeight: 1.15, color: "#FFFFFF", textShadow: SHADOW }}>{cap.big}</div>
            ) : (
              <>
                {cap.small && <div style={{ fontFamily: small, fontWeight: 500, fontSize: sm, color: "#FFFFFF", textShadow: SHADOW, marginBottom: 4 }}>{cap.small}</div>}
                <div style={{ fontFamily: big, fontWeight: 800, fontSize: size, lineHeight: 1, color: RED, whiteSpace: "nowrap", WebkitTextStroke: `7px ${CREAM}`, paintOrder: "stroke fill", textShadow: "0 0 14px rgba(243,235,221,0.95)" }}>{cap.big}</div>
              </>
            )}
            </div>
          </div>
        )
      )}
    </AbsoluteFill>
  );
};

// Номер пункта перечисления (её правка 12.11): круг с цифрой над подписью слева, выпрыгивает и уходит
const NumBadge: React.FC<{ n: number; t: number; d: number; font: string; top: number }> = ({ n, t, d, font, top }) => {
  const k = interpolate(t, [0, 0.3], [0, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  const o = interpolate(t, [0, 0.12, d - 0.25, d], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    // «нам нужны цифры более эстетичные не в кружке» (12.11): крупная антиква курсивом «01» + тонкая черта, без плашки
    <div style={{ position: "absolute", left: 72, top: `calc(${top * 100}% - 230px)`, opacity: o, transform: `translateY(${(1 - k) * 24}px)`, display: "flex", alignItems: "flex-end", gap: 18 }}>
      <div style={{ fontFamily: font, fontWeight: 400, fontSize: 170, lineHeight: 0.9, color: CREAM, textShadow: "0 4px 22px rgba(0,0,0,0.55)" }}>{String(n).padStart(2, "0")}</div>
      <div style={{ width: 90 * k, height: 3, background: CREAM, marginBottom: 26, boxShadow: "0 2px 8px rgba(0,0,0,0.5)" }} />
    </div>
  );
};

// Заголовок первые секунды: одно предложение, красный с кремовой обводкой (как ключевые слова), вверху кадра; длинный делится на две строки
const Title: React.FC<{ text: string; to: number; t: number; font: string }> = ({ text, to, t, font }) => {
  const words = text.split(" ");
  let lines = [text];
  if (text.length > 20 && words.length > 1) {
    let best = 1;
    for (let i = 1; i < words.length; i++) if (Math.abs(words.slice(0, i).join(" ").length - words.slice(i).join(" ").length) < Math.abs(words.slice(0, best).join(" ").length - words.slice(best).join(" ").length)) best = i;
    lines = [words.slice(0, best).join(" "), words.slice(best).join(" ")];
  }
  const size = Math.min(lines.length > 1 ? 104 : 130, 900 / (Math.max(...lines.map((l) => l.length)) * 0.42));  // 12.11: два ряда по 130 закрывали глаза (tf-clients, rule:0108)
  const o = interpolate(t, [0, 0.25, to - 0.35, to], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 60, right: 120, top: SAFE_TOP, textAlign: "center", opacity: o, transform: `translateY(${(1 - Math.min(1, o * 1.5)) * 12}px)` }}>
      {lines.map((l) => (
        <div key={l} style={{ fontFamily: font, fontWeight: 800, fontSize: size, lineHeight: 1, color: RED, WebkitTextStroke: `7px ${CREAM}`, paintOrder: "stroke fill", textShadow: "0 0 14px rgba(243,235,221,0.95)" }}>{l}</div>
      ))}
    </div>
  );
};

// Безопасная зона Reels; подписи справа 136 px — запас 16 px на тень и подложку (Проверяющий 11.11) (её правка 11.11: «"где сценарии?" слишком высоко… учитывай рамки инсты»): текст не выше 270 px сверху
// и не ниже 420 px снизу (подпись и кнопки Reels) — как у Проверяющего (critic.py, in_frame, rule:0157)
const SAFE_TOP = 270;
const SAFE_BOTTOM = 440;  // «читай описание» — внизу, над подписью Reels (Критик 11.11: на 670 px надпись висела на лице)

// Концовка «читай описание»: внизу, над подписью Инсты, со стрелкой вниз, которая покачивается (её правка 11.11:
// «"читай описание" слишком высоко, должно быть внизу и со стрелочкой, которая ведёт вниз»)
const OutroDown: React.FC<{ text: string; t: number; font: string }> = ({ text, t, font }) => {
  // 12.11 по рефам (research/2026-11-12-концовки-читай-описание.md): компактная капсула-кнопка вместо крупного текста,
  // стрелка отдельно с отступом 36 px, лёгкий «отскок» при появлении
  const k = interpolate(t, [0.05, 0.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.4)) });
  const a = interpolate(t, [0.35, 0.7], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const bob = Math.sin(t * 5) * 9;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: SAFE_BOTTOM - 20, display: "flex", flexDirection: "column", alignItems: "center", gap: 36 }}>  {/* «"читай описание" должно быть по центру четко выровнено» (13.11) */}
      <div style={{ opacity: Math.min(1, k), transform: `scale(${0.85 + 0.15 * k})`, display: "flex", alignItems: "center", gap: 18, padding: "22px 40px 24px", borderRadius: 999, background: CREAM, boxShadow: "0 14px 40px rgba(0,0,0,0.45)" }}>
        <div style={{ fontFamily: font, fontWeight: 600, fontSize: 50, lineHeight: 1, letterSpacing: -0.5, color: "#1C1A17", whiteSpace: "nowrap" }}>{text}</div>
      </div>
      <svg width={64} height={72} viewBox="0 0 84 96" style={{ opacity: a, transform: `translateY(${bob}px)`, filter: "drop-shadow(0 3px 8px rgba(0,0,0,0.6))" }}>
        <path d="M42 8 V80 M18 56 L42 82 L66 56" fill="none" stroke={CREAM} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </div>
  );
};

// Концовка с обложкой полного интервью: карточка выезжает с лёгким наклоном и «отскоком», значок ▶ пульсирует, сверху призыв
const OutroCover: React.FC<{ cover: string; text: string; t: number; font: string }> = ({ cover, text, t, font }) => {
  const k = interpolate(t, [0.15, 0.75], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(1.6)) });
  const pulse = 1 + 0.07 * Math.sin(t * 7);
  const txt = interpolate(t, [0.05, 0.5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <>
      <div style={{ position: "absolute", left: 50, right: 50, top: "11%", textAlign: "center", fontFamily: font, fontWeight: 700, fontSize: 56, lineHeight: 1.15, color: "#FFFFFF", textShadow: SHADOW, opacity: txt, transform: `translateY(${(1 - txt) * -20}px)` }}>{text} ↓</div>
      <div style={{ position: "absolute", left: 60, right: 60, top: "24%", opacity: k, transform: `translateY(${(1 - k) * 160}px) rotate(${(1 - k) * -4 + Math.sin(t * 2) * 0.6}deg) scale(${0.82 + 0.18 * k})` }}>
        <div style={{ position: "relative", borderRadius: 28, overflow: "hidden", boxShadow: "0 24px 70px rgba(0,0,0,0.65)", border: "4px solid rgba(255,255,255,0.9)" }}>
          <img src={staticFile(cover)} style={{ width: "100%", display: "block" }} />
          <div style={{ position: "absolute", left: "50%", top: "50%", width: 150, height: 150, marginLeft: -75, marginTop: -75, borderRadius: 75, background: "rgba(220,30,30,0.92)", transform: `scale(${pulse})`, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 0 40px rgba(0,0,0,0.5)" }}>
            <div style={{ width: 0, height: 0, marginLeft: 12, borderTop: "34px solid transparent", borderBottom: "34px solid transparent", borderLeft: "56px solid #fff" }} />
          </div>
        </div>
      </div>
    </>
  );
};

const STICKER_MAX_H = 640; // px из 1920: наклейка в верхних ~20 % и не опускается на лицо (реф: y 4–30 %)
// Наклейка ЮДЖИСИ: картинка/видео без рамки и тени, позиция и ширина в долях кадра, жёсткое появление; подпись-антиква сбоку
// Фото на весь кадр — медленный наезд 1→1,08 (14.11: неподвижное фото 3 с Проверяющий считает зависанием)
const StickerView: React.FC<{ k: Sticker; serif: string; t: number }> = ({ k, serif, t }) => k.full ? (
  <AbsoluteFill style={k.video ? (k.zoom ? { transform: `scale(${k.zoom})` } : undefined) : { transform: `scale(${interpolate(t, [k.from, k.to], [1, 1.08], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * (k.zoom ?? 1)})` }}>{k.video ? <OffthreadVideo src={staticFile(k.src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : <Img src={staticFile(k.src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />}
    {k.label && <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: "30%", background: "linear-gradient(to bottom, rgba(0,0,0,0.62), rgba(0,0,0,0.45) 60%, rgba(0,0,0,0))" }} />}
    {k.label && <div style={{ position: "absolute", left: "6.5%", top: 300, maxWidth: "80%", fontFamily: serif, fontSize: 60, lineHeight: 1.05, color: "#F3E4EE", textShadow: "0 2px 14px rgba(0,0,0,0.85), 0 0 4px rgba(0,0,0,0.6)" }}>{k.label}</div>}</AbsoluteFill>
) : (
  <div style={{ position: "absolute", left: `${k.x * 100}%`, top: `${k.y * 100}%`, width: `${k.w * 100}%`, ...(k.soft ? { opacity: interpolate(t - k.from, [0, 0.3], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }), transform: `scale(${interpolate(t - k.from, [0, 0.3], [0.9, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) })})`, transformOrigin: "50% 0%" } : {}) }}>
    {k.video ? <OffthreadVideo src={staticFile(k.src)} muted style={{ width: "100%", maxHeight: STICKER_MAX_H, objectFit: "contain", objectPosition: "left top", display: "block" }} /> : <Img src={staticFile(k.src)} style={{ width: "100%", maxHeight: k.h ?? STICKER_MAX_H, objectFit: "contain", objectPosition: k.h ? "center top" : "left top", display: "block" }} />}
    {k.label && <div style={{ fontFamily: serif, fontSize: 54, lineHeight: 1.05, color: "#F3E4EE", marginTop: 12, textShadow: "0 2px 10px rgba(0,0,0,0.5)" }}>{k.label}</div>}
  </div>
);

// Заголовок ЮДЖИСИ: светлая антиква строчными, *слово* — курсивом; подстрока гротеском; тёмная виньетка сверху; без анимации
// size — размер шрифта заголовка (16.11: заголовок в 2–3 строки садился на голову; меньший размер = меньше строк, заголовок над головой)
const SerifTitle: React.FC<{ text: string; sub?: string; serif: string; grot: string; size?: number }> = ({ text, sub, serif, grot, size = 104 }) => (
  <>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.25) 22%, rgba(0,0,0,0) 34%)" }} />
    <div style={{ position: "absolute", left: 80, right: 130, top: SAFE_TOP + 24, color: "#F3E4EE" }}>
      <div style={{ fontFamily: serif, fontSize: size, lineHeight: 1.02, letterSpacing: 1 }}>
        {text.split(/(\*[^*]+\*)/).map((part, i) => (part.startsWith("*") ? <span key={i} style={{ fontStyle: "italic" }}>{part.slice(1, -1)}</span> : <span key={i}>{part}</span>))}
      </div>
      {sub && <div style={{ fontFamily: grot, fontWeight: 400, fontSize: Math.round(46 * Math.max(0.8, size / 104)), marginTop: 14 }}>{sub}</div>}
    </div>
  </>
);

// Заголовок «реф-2» (knowledge/styles/ref2-krujok.md): антиква целиком курсивом, по центру, строки через « / », появление по строке
const SerifCenterTitle: React.FC<{ text: string; t: number; serif: string }> = ({ text, t, serif }) => (
  <div style={{ position: "absolute", left: 80, right: 130, top: 960, textAlign: "center", color: "#F6EBDD" }}>
    {text.split(" / ").map((l, i) => (
      <div key={l} style={{ fontFamily: serif, fontStyle: "italic", fontSize: 96, lineHeight: 1.0, opacity: t >= i * 0.25 ? 1 : 0, textShadow: "0 2px 16px rgba(0,0,0,0.35)" }}>{l}</div>
    ))}
  </div>
);
