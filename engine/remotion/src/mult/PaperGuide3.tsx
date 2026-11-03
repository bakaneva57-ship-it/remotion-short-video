import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Caption as CaptionWord } from "@remotion/captions";
import dialog from "../data/mult-dialog4.json";
import captionsJson from "../../public/mult/guide-captions.json";
import { buildPhrases } from "../reel80/phrases";
import { KineticText } from "../reel80/KineticText";
import { REEL_FONT } from "../reel80/font";
import { Music, SFX, Sfx } from "../reel80/sound";
import { Head } from "./PaperDialog";

// Версия 3: без плашек и вставок-надписей. Динамика: смена локаций, крупности планов, поз, ходьба и уход героев.
// Субтитры всегда в нижней полосе (y 1060-1240), персонажи выше: текст никогда не на лице.
export const GUIDE3_FRAMES = dialog.frames + 20;
const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Who = "hero" | "claude";
const PHRASES = buildPhrases(captionsJson as CaptionWord[], 6);

type Actor = {
  readonly who: Who;
  readonly pose: string; // имя позы; для ходьбы pose="walk" (А/Б чередуются) или "run"
  readonly x0: number; // центр по горизонтали в начале сегмента (px)
  readonly x1?: number; // и в конце, если движется
  readonly flip?: boolean; // зеркально (персонаж смотрит влево)
  readonly h?: number; // высота
};
type Seg =
  | { readonly w: number; readonly kind: "wide"; readonly bg: string; readonly actors: readonly Actor[]; readonly cam?: number }
  | { readonly w: number; readonly kind: "head"; readonly bg: string; readonly who: Who; readonly emotion: string; readonly mirror?: boolean }
  | { readonly w: number; readonly kind: "shot"; readonly src: string; readonly bg: string };

const H = 610;
const PLAN: readonly (readonly Seg[])[] = [
  // 0 «ты шо одну задачку делаешь пять часов»
  [
    { w: 0.55, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "point", x0: 260 }, { who: "claude", pose: "cross", x0: 780, h: 660 }] },
    { w: 0.45, kind: "head", bg: "roomC", who: "hero", emotion: "angry" },
  ],
  // 1 «Так у меня память забита»
  [{ w: 1, kind: "head", bg: "roomC", who: "claude", emotion: "sad" }],
  // 2 «придумай решение, посмотри мой комп, удали всё г*вно»: герой подходит
  [
    { w: 0.6, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "walk", x0: -140, x1: 330 }, { who: "claude", pose: "proud", x0: 800, h: 560 }] },
    { w: 0.4, kind: "head", bg: "roomC", who: "hero", emotion: "smirk", mirror: true },
  ],
  // 3 «Г*вна найдено на 40 гигов»: реальный скрин со списком групп
  [
    { w: 0.4, kind: "head", bg: "roomC", who: "claude", emotion: "smirk" },
    { w: 0.6, kind: "shot", src: "files", bg: "roomC" },
  ],
  // 4 «А что, так можно было?»
  [{ w: 1, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "shrug", x0: 300 }, { who: "claude", pose: "think", x0: 790 }] }],
  // 5 «Нужно. Скажите, какую группу удалить»
  [
    { w: 0.5, kind: "head", bg: "roomC", who: "claude", emotion: "grin", mirror: true },
    { w: 0.5, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "lean", x0: 250, h: 640 }, { who: "claude", pose: "lookdown", x0: 760 }] },
  ],
  // 6 «Давай вот эту, с голыми фотками»
  [{ w: 1, kind: "head", bg: "roomC", who: "hero", emotion: "grin" }],
  // 7 «Эту я спрячу себе в тайную папку»: Клод уходит
  [
    { w: 0.35, kind: "head", bg: "roomC", who: "claude", emotion: "smirk" },
    { w: 0.65, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "point", x0: 250 }, { who: "claude", pose: "walk", x0: 760, x1: 1450, flip: true }] },
  ],
  // 8 «Клод, етить твою!»: герой бежит следом
  [
    { w: 0.4, kind: "head", bg: "roomC", who: "hero", emotion: "angry" },
    { w: 0.6, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "run", x0: 250, x1: 1450 }] },
  ],
  // 9 «Ладно. Очистите корзину, и всё будет гуд»: новая локация, герой приходит
  [
    { w: 0.5, kind: "wide", bg: "roomC", actors: [{ who: "claude", pose: "hip", x0: 400, h: 650 }, { who: "hero", pose: "walk", x0: 1250, x1: 800, flip: true }] },
    { w: 0.5, kind: "head", bg: "roomC", who: "claude", emotion: "grin" },
  ],
  // 10 «40 гигабайт?»
  [{ w: 1, kind: "head", bg: "roomC", who: "hero", emotion: "shock", mirror: true }],
  // 11 «Да. Вместо 13 в начале»: реальный скрин результата
  [
    { w: 0.3, kind: "head", bg: "roomC", who: "claude", emotion: "smirk" },
    { w: 0.7, kind: "shot", src: "chat", bg: "roomC" },
  ],
  // 12 «Да ты гений, бро!»
  [{ w: 1, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "joy", x0: 270 }, { who: "claude", pose: "proud", x0: 780, h: 560 }], cam: 1.1 }],
  // 13 «Читай гайд в описании и сохраняй»
  [
    { w: 0.5, kind: "head", bg: "roomC", who: "claude", emotion: "grin" },
    { w: 0.5, kind: "wide", bg: "roomC", actors: [{ who: "hero", pose: "wave", x0: 280 }, { who: "claude", pose: "thumbs", x0: 780 }] },
  ],
];

// Звук под каждое действие: шаги при ходьбе и беге, взмах на смене позы/плана, поп на появлении скрина.
type Snd = { readonly at: number; readonly src: string; readonly vol: number; readonly len?: number };
const buildSounds = (shots: readonly Shot[]): Snd[] => {
  const out: Snd[] = [];
  shots.forEach((sh, i) => {
    const seg = sh.seg;
    if (i > 0) out.push({ at: sh.from, src: SFX.swish, vol: 0.16, len: 12 });
    if (seg.kind === "shot") out.push({ at: sh.from + 0.05, src: SFX.popWhoosh, vol: 0.32, len: 18 });
    if (seg.kind === "wide") {
      for (const a of seg.actors) {
        if (a.x1 === undefined) continue;
        const run = a.pose === "run";
        const gap = run ? 0.17 : 0.3;
        for (let t = sh.from + 0.1; t < sh.to - 0.05; t += gap) {
          out.push({ at: t, src: run ? SFX.stepFast : SFX.step, vol: run ? 0.5 : 0.42, len: 8 });
        }
      }
    }
  });
  out.push({ at: 23.75, src: SFX.popWhoosh, vol: 0.32, len: 18 });
  return out;
};

const BOTTOM_CARD = { from: 23.75, to: 26.5 }; // «голые фотки»: скрин внизу под субтитрами (размыт)

type Shot = { readonly from: number; readonly to: number; readonly seg: Seg; readonly line: number };
const SHOTS: Shot[] = [];
dialog.lines.forEach((l, i) => {
  const start = i === 0 ? 0 : l.start - 0.08;
  const end = i + 1 < dialog.lines.length ? dialog.lines[i + 1].start - 0.08 : GUIDE3_FRAMES / FPS;
  const plan = PLAN[i];
  const sum = plan.reduce((n, s) => n + s.w, 0);
  let acc = start;
  for (const seg of plan) {
    const d = ((end - start) * seg.w) / sum;
    SHOTS.push({ from: acc, to: acc + d, seg, line: i });
    acc += d;
  }
});

const SOUNDS = buildSounds(SHOTS);

const Person: React.FC<{ readonly a: Actor; readonly frame: number; readonly p: number; readonly speaking: boolean }> = ({ a, frame, p, speaking }) => {
  const e = dialog.env[a.who];
  const talk = e[Math.min(frame, e.length - 1)] ?? 0;
  const moving = a.x1 !== undefined;
  const x = a.x0 + ((a.x1 ?? a.x0) - a.x0) * interpolate(p, [0, 1], [0, 1], clamp);
  let pose = a.pose;
  if (a.pose === "walk") pose = Math.floor(frame / 6) % 2 === 0 ? "walkA" : "walkB";
  const step = moving ? Math.abs(Math.sin(frame / 3)) * 16 : 0;
  const sway = moving ? 0 : Math.sin(frame / 12 + (a.who === "hero" ? 0 : 2)) * 1.2 + talk * 2.4;
  const h = a.h ?? H;
  // «walk» у героя нарисован лицом вправо, у Клода лицом влево
  const natural = a.who === "hero" ? 1 : -1;
  const dir = a.flip ? -natural : natural;
  const flipX = a.pose === "run" ? (a.flip ? -1 : 1) : a.pose === "walk" ? (dir === natural ? 1 : -1) : a.flip ? -1 : 1;
  return (
    <div
      style={{
        position: "absolute", left: x, bottom: 855, height: h, transform: `translateX(-50%) translateY(${-step - talk * 14}px) rotate(${sway}deg) scaleX(${flipX}) scale(${speaking ? 1.03 : 0.99})`,
        transformOrigin: "50% 100%", filter: speaking ? "none" : "brightness(0.86)",
      }}
    >
      <Img src={staticFile(`mult/paper/${a.who}-pose-${pose}.png`)} style={{ height: "100%", width: "auto", display: "block", filter: "drop-shadow(0 14px 12px rgba(0,0,0,0.4))" }} />
    </div>
  );
};

export const PaperGuide3: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const shot = SHOTS.find((s) => t >= s.from && t < s.to) ?? SHOTS[SHOTS.length - 1];
  const seg = shot.seg;
  const p = interpolate(t, [shot.from, shot.to], [0, 1], clamp);
  const since = (t - shot.from) * FPS;
  const active = dialog.lines.find((l) => t >= l.start - 0.05 && t < l.end + 0.1);
  const flash = interpolate(since, [0, 2], [0.28, 0], clamp);
  const enter = spring({ frame: since - 1, fps, config: { damping: 14, stiffness: 120 } });
  const bg = seg.bg;
  const isHead = seg.kind === "head";
  const bgScale = isHead ? 1.4 : seg.kind === "wide" ? (seg.cam ?? 1.02) : 1.12;
  const bgDrift = interpolate(p, [0, 1], [0, 1], clamp) * 0.05;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0e1020", overflow: "hidden" }}>
      <AbsoluteFill style={{ backgroundColor: "#b08a60" }}>
        <AbsoluteFill style={{ transform: isHead ? `scale(${bgScale + bgDrift}) ${seg.mirror ? "scaleX(-1)" : ""}` : "none", transformOrigin: "50% 40%", filter: isHead ? "blur(6px) brightness(0.7)" : "none" }}>
        <Img src={staticFile(`mult/paper/${bg}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </AbsoluteFill>
      </AbsoluteFill>
      {seg.kind === "wide" && (
        <AbsoluteFill style={{ opacity: enter }}>
          {seg.actors.map((a, i) => (
            <Person key={i} a={a} frame={frame} p={p} speaking={active?.who === a.who} />
          ))}
        </AbsoluteFill>
      )}
      {seg.kind === "head" && (
        <AbsoluteFill style={{ transform: seg.mirror ? "scaleX(-1)" : undefined }}>
          <div style={{ position: "absolute", inset: 0, transform: seg.mirror ? "scaleX(1)" : undefined }}>
            <Head who={seg.who} emotion={seg.emotion} frame={frame} since={since} env={dialog.env} />
          </div>
        </AbsoluteFill>
      )}
      {seg.kind === "shot" && (
        <div style={{ position: "absolute", left: 40, right: 40, top: 360, transform: `scale(${0.94 + 0.06 * enter})`, borderRadius: 18, overflow: "hidden", boxShadow: "0 24px 50px rgba(0,0,0,0.55)", border: "12px solid #fff6e6", background: "#fff" }}>
          {seg.src === "files" ? (
            <div style={{ background: "#fff", padding: "50px 52px 56px", fontFamily: REEL_FONT, color: "#111" }}>
              <div style={{ fontSize: 74, fontWeight: 800, lineHeight: 1.1 }}>Старые файлы: подробный просмотр</div>
              <div style={{ fontSize: 60, fontWeight: 800, marginTop: 34 }}>Видео IMG_… (с телефона)</div>
              <div style={{ fontSize: 96, fontWeight: 800, marginTop: 20, color: "#c0392b" }}>251 файл · 7,54 ГБ</div>
            </div>
          ) : seg.src === "chat" ? (
            <div style={{ background: "#15171c", padding: "52px 52px 56px", fontFamily: REEL_FONT, color: "#f3f4f6", fontSize: 54, lineHeight: 1.3, fontWeight: 500 }}>
              <b style={{ fontWeight: 800 }}>Место освободится по-настоящему, когда вы очистите Корзину:</b> в ней уже около 14 ГБ (дубликаты 2,8 + две группы 1,3 + эти 9,44). После очистки свободно будет примерно <b style={{ fontWeight: 800 }}>41 ГБ</b>, то есть вместо 13 ГБ в начале.
            </div>
          ) : (
            <Img src={staticFile(seg.src)} style={{ width: "100%", display: "block" }} />
          )}
        </div>
      )}
      <div style={{ position: "absolute", left: 0, right: 0, top: 1000, height: 920, background: "linear-gradient(180deg, rgba(20,12,6,0) 0%, rgba(20,12,6,0.55) 35%, rgba(20,12,6,0.7) 100%)", pointerEvents: "none" }} />
      {t >= BOTTOM_CARD.from && t <= BOTTOM_CARD.to && (
        <div style={{ position: "absolute", left: 40, right: 40, top: 1330 + (1 - spring({ frame: frame - BOTTOM_CARD.from * FPS, fps, config: { damping: 13, stiffness: 140 } })) * 600, borderRadius: 16, overflow: "hidden", border: "10px solid #fff6e6", boxShadow: "0 20px 44px rgba(0,0,0,0.55)", transform: "rotate(-1.2deg)" }}>
          <Img src={staticFile("mult/res/eta-bottom.jpg")} style={{ width: "100%", display: "block" }} />
        </div>
      )}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      <AbsoluteFill style={{ ["--r80-font" as string]: REEL_FONT }}>
        <KineticText phrases={PHRASES} top={1085} />
      </AbsoluteFill>
      {SOUNDS.map((x, i) => (
        <Sfx key={i} src={x.src} volume={x.vol} atFrame={Math.round(x.at * FPS)} maxFrames={x.len ?? 14} />
      ))}
      <Music durationInFrames={GUIDE3_FRAMES} dips={[]} track="assets/music/mixkit-644.mp3" volume={0.05} />
      <Audio src={staticFile("mult/dialog4.wav")} />
    </AbsoluteFill>
  );
};
