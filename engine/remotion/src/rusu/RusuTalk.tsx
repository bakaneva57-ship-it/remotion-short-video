// «Русу + Тимочко»: быстрая нарезка одного дубля (смена крупности ≈ 1 с), подпись 1–3 слова в середине, чёрные карточки,
// вставки на весь экран, окна-скрины со скруглёнными углами. Стиль: knowledge/styles/rusu-timochko.md. План: scripts/plans/rusu_opus.py.
import React from "react";
import { loadFont as interTight } from "@remotion/google-fonts/InterTight";
import { AbsoluteFill, Audio, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";

const WHITE = "#FFFFFF";
const YELLOW = "#F6E47E";
const OUTLINE = "#D2693E";  // обводка окон: терракота (решение 8.11; запасной #C2418B)
const CAP = 84;
const ease = Easing.out(Easing.cubic);
const SFX_VOL = 0.12;

type Cap = { from: number; to: number; words: { text: string; accent: boolean }[] };
type Full = { from: number; to: number; src: string; at: number; crop?: boolean; nocap?: boolean; zoom?: number };
type Win = { from: number; to: number; src: string; video?: boolean; at?: number; w: number; h: number; zoom?: number };
export type RusuPlan = {
  video: string; duration: number; anchor: [number, number]; shots: { from: number; to: number; zoom: number; dx?: number }[]; captions: Cap[];
  cards: { from: number; to: number; text: string; src: string; video: boolean }[]; fulls: Full[]; windows: Win[]; music: { src: string; volume: number }; end: { from: number };
};
export const rusuFrames = (p: RusuPlan) => Math.round(p.duration * 30);

const Sfx: React.FC<{ from: number; to: number; src: string }> = ({ from, to, src }) => {
  const d = Math.max(4, Math.round(Math.min(0.6, to - from) * 30));
  return <Sequence from={Math.round(from * 30)} durationInFrames={d}><Audio src={staticFile(`assets/sfx/${src}`)}
    volume={(x) => SFX_VOL * interpolate(x, [d - 5, d], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} /></Sequence>;
};

const Media: React.FC<{ src: string; video?: boolean; at?: number; from: number; style: React.CSSProperties }> = ({ src, video, at, from, style }) =>
  video ? <Sequence from={Math.round(from * 30)} layout="none"><OffthreadVideo src={staticFile(src)} muted startFrom={Math.round((at ?? 0) * 30)} style={style} /></Sequence>
    : <Img src={staticFile(src)} style={style} />;

export const RusuTalk: React.FC<{ plan: RusuPlan }> = ({ plan }) => {
  const [family] = React.useState(() => interTight("normal", { weights: ["800", "900"], subsets: ["latin", "cyrillic"] }).fontFamily);
  const frame = useCurrentFrame();
  const t = frame / 30;
  const shot = plan.shots.find((s) => t >= s.from && t < s.to) ?? plan.shots[plan.shots.length - 1];
  const win = plan.windows.find((w) => t >= w.from && t < w.to);
  const card = plan.cards.find((c) => t >= c.from && t < c.to);
  const full = plan.fulls.find((c) => t >= c.from && t < c.to);
  const cap = plan.captions.find((c) => t >= c.from && t < c.to);
  const drift = 1 + 0.03 * Math.min(1, (t - shot.from) / Math.max(0.5, shot.to - shot.from));  // лёгкий наезд внутри плана
  const z = shot.zoom * drift;
  const fade = interpolate(t, [plan.end.from, plan.duration], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pop = (a: number) => interpolate(t, [a, a + 0.18], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });
  const capY = win ? 0.53 : 0.59;
  const total = rusuFrames(plan);
  return (
    <AbsoluteFill style={{ background: "black", fontFamily: family }}>
      <style>{`@font-face{font-family:'RusuDruk';src:url('${staticFile("fonts/DrukCyr-Bold.woff2")}') format('woff2');}`}</style>
      <AbsoluteFill style={{ transform: `scale(${z})`, transformOrigin: `${(plan.anchor[0] + (shot.dx ?? 0)) * 100}% ${plan.anchor[1] * 100}%` }}>
        <OffthreadVideo src={staticFile(plan.video)} />
      </AbsoluteFill>
      {full && <AbsoluteFill style={{ opacity: pop(full.from) }}>
        <Media src={full.src} video from={full.from} at={full.at} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${(full.crop ? 1.32 : full.zoom ?? 1) + 0.05 * (t - full.from)})`, transformOrigin: full.crop ? "0% 100%" : undefined }} />
      </AbsoluteFill>}
      {full?.crop && (  // у мужчины в кофте вшиты чужие английские субтитры: блюрим, а не режем (решение 8.11)
        <div style={{ position: "absolute", left: 120, top: 690, width: 1240, height: 430, borderRadius: 120, opacity: pop(full.from),
          backdropFilter: "blur(64px)", WebkitBackdropFilter: "blur(64px)", background: "rgba(150,148,142,0.62)",  // подложка в тон свитера: текст под ней не читается
          WebkitMaskImage: "radial-gradient(ellipse at center, black 62%, transparent 100%)", maskImage: "radial-gradient(ellipse at center, black 62%, transparent 100%)" } as React.CSSProperties} />)}
      {win && (
        <div style={{ position: "absolute", left: (1080 - win.w) / 2, top: 1090, width: win.w, height: win.h, borderRadius: 34, overflow: "hidden",
          border: `5px solid ${OUTLINE}`, boxShadow: "0 16px 44px rgba(0,0,0,0.5)", background: "#111", opacity: pop(win.from),
          transform: `scale(${0.9 + 0.1 * pop(win.from)})` }}>
          <Media src={win.src} video={win.video} from={win.from} at={win.at} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${win.zoom ?? 1})` }} />
        </div>)}
      {card && (
        <AbsoluteFill style={{ background: "black" }}>
          <Media src={card.src} video={card.video} from={card.from} at={0} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.04 + 0.06 * (t - card.from)})` }} />
          <AbsoluteFill style={{ background: "rgba(0,0,0,0.38)", alignItems: "center", justifyContent: "center", padding: "0 60px" }}>
            <div style={{ fontFamily: "RusuDruk, Impact, sans-serif", color: WHITE, fontSize: 190, lineHeight: 0.95, textAlign: "center", textTransform: "uppercase",
              textShadow: "0 6px 26px rgba(0,0,0,0.55)", transform: `scale(${0.85 + 0.15 * pop(card.from)})`, opacity: pop(card.from) }}>
              {card.text.split(" ").map((w, i, a) => <div key={i} style={{ color: i === a.length - 1 ? YELLOW : WHITE }}>{w}</div>)}
            </div>
          </AbsoluteFill>
        </AbsoluteFill>)}
      {cap && !card && !(full?.crop || full?.nocap) && (
        <div style={{ position: "absolute", left: 50, right: 50, top: capY * 1920, transform: "translateY(-50%)", textAlign: "center", fontWeight: 900, fontSize: CAP,
          letterSpacing: "-0.03em", lineHeight: 1.02, textShadow: "0 2px 4px rgba(0,0,0,0.55), 0 4px 18px rgba(0,0,0,0.6), 0 0 36px rgba(0,0,0,0.45)",
          opacity: fade } as React.CSSProperties}>
          {cap.words.map((w, i) => <span key={i} style={{ color: w.accent ? YELLOW : WHITE, marginRight: 18, display: "inline-block" }}>{w.text}</span>)}
        </div>)}
      <AbsoluteFill style={{ background: `rgba(0,0,0,${1 - fade})` }} />
      <Audio src={staticFile(plan.music.src)} volume={(f) => plan.music.volume * interpolate(f, [0, 20, total - 18, total], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {plan.cards.map((c) => <Sfx key={`c${c.from}`} from={c.from} to={c.to} src="pop-whoosh.mp3" />)}
      {plan.fulls.map((c) => <Sfx key={`f${c.from}`} from={c.from} to={c.to} src="swish.wav" />)}
      {plan.windows.map((c) => <Sfx key={`w${c.from}`} from={c.from} to={c.to} src="mouseclick.wav" />)}
    </AbsoluteFill>
  );
};
