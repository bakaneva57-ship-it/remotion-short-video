import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame, interpolate } from "remotion";
import { REEL_FONT } from "../reel80/font";

// Голос: Fish «Заботливый Женский Голос» (63c52cd8…), разметка эмоций, scripts/make_vibe_voice.py.
// «Что если проснёшься с тягой к вайбкодингу»: сцены из Blender (docs/projects/vibe-reel/BRIEF.md),
// сверху метка «ДЕНЬ N», под ней фраза целиком с синими ключевыми словами (как в рефе @ND_YAR), голос Fish.
const FPS = 30;
const BLUE = "#4FA3FF";

type Scene = { clip: string; clipFrames: number; voice: string; voiceSec: number; label: string; text: string; hl: string[] };

const SCENES: Scene[] = [
  { clip: "s01", clipFrames: 150, voice: "01", voiceSec: 4.88, label: "ДЕНЬ 1", text: "Что если однажды утром ты проснёшься с неудержимой тягой к вайбкодингу?", hl: ["неудержимой", "тягой", "к", "вайбкодингу?"] },
  { clip: "s02", clipFrames: 120, voice: "02", voiceSec: 2.85, label: "ДЕНЬ 2", text: "На следующий день ты делаешь первые пять сайтов,", hl: ["первые", "пять", "сайтов,"] },
  { clip: "s03", clipFrames: 120, voice: "03", voiceSec: 3.55, label: "ДЕНЬ 3", text: "и их сразу берут в журналы и музеи как искусство нового времени.", hl: ["журналы", "музеи"] },
  { clip: "s04", clipFrames: 150, voice: "04", voiceSec: 5.90, label: "ДЕНЬ 7", text: "Клиент приносит миллион рублей наличкой, чтобы ты нажала одну кнопку и сделала ему такой же.", hl: ["миллион", "рублей", "наличкой,"] },
  { clip: "s05", clipFrames: 120, voice: "05", voiceSec: 2.95, label: "ДЕНЬ 30", text: "Скоро ты осваиваешь автомонтаж видео через Клода,", hl: ["автомонтаж", "видео"] },
  { clip: "s06", clipFrames: 120, voice: "06", voiceSec: 3.21, label: "ГОД 1", text: "и каждое пятое видео в интернете — твоё.", hl: ["каждое", "пятое", "видео"] },
  { clip: "s07", clipFrames: 120, voice: "07", voiceSec: 4.88, label: "ГОД 2", text: "Учёные бьют тревогу: теория мёртвого интернета сбывается слишком быстро.", hl: ["бьют", "тревогу:", "мёртвого", "интернета"] },
  { clip: "s08", clipFrames: 150, voice: "08", voiceSec: 6.06, label: "ГОД 3", text: "Трамп дарит тебе замок в Америке, охрану и миллион долларов, чтобы тебя не перекупил Путин.", hl: ["замок", "в", "Америке,", "Путин."] },
  { clip: "s10", clipFrames: 120, voice: "10", voiceSec: 3.92, label: "ГОД 5", text: "Постепенно все сайты в интернете становятся твоими.", hl: ["все", "сайты"] },
  { clip: "s11", clipFrames: 150, voice: "11", voiceSec: 4.57, label: "ГОД 7", text: "Прилетает НЛО и хочет поговорить с самым крутым человеком на Земле.", hl: ["НЛО", "самым", "крутым"] },
  { clip: "s12", clipFrames: 120, voice: "12", voiceSec: 3.97, label: "ГОД 8", text: "ООН выдвигает твою кандидатуру.", hl: ["ООН", "кандидатуру."] },
  { clip: "s13", clipFrames: 75, voice: "13", voiceSec: 2.43, label: "", text: "А потом ты просыпаешься.", hl: ["просыпаешься."] },
];

const sceneFrames = (s: Scene): number => Math.ceil((s.voiceSec + 0.3) * FPS);
const starts = SCENES.reduce<number[]>((acc, s, i) => [...acc, i === 0 ? 0 : acc[i - 1] + sceneFrames(SCENES[i - 1])], []);
export const VIBE_FRAMES: number = starts[starts.length - 1] + sceneFrames(SCENES[SCENES.length - 1]);

const Caption: React.FC<{ s: Scene }> = ({ s }) => {
  const f = useCurrentFrame();
  const appear = interpolate(f, [0, 6], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", fontFamily: REEL_FONT }}>
      {/* затемнение сверху: голубые слова читаются и на светлых стенах музея */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 620, background: "linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.35) 55%, rgba(0,0,0,0))" }} />
      {s.label && (
        <div style={{ marginTop: 150, padding: "8px 22px", borderRadius: 12, background: "rgba(10,12,20,0.78)", color: "#fff", fontSize: 30, fontWeight: 700, letterSpacing: 3, opacity: appear }}>
          {s.label}
        </div>
      )}
      <div style={{ marginTop: s.label ? 26 : 214, width: 940, textAlign: "center", fontSize: 54, fontWeight: 700, lineHeight: 1.18, color: "#fff", textShadow: "0 3px 12px rgba(0,0,0,0.85), 0 0 3px rgba(0,0,0,0.9)", opacity: appear }}>
        {s.text.split(" ").map((w, i) => (
          <span key={i} style={{ color: s.hl.indexOf(w) >= 0 ? BLUE : "#fff" }}>{w} </span>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const VibeReel: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    {SCENES.map((s, i) => {
      const dur = sceneFrames(s);
      // клип короче фразы — чуть замедляем, длиннее — обрезается
      const rate = Math.min(1, s.clipFrames / dur);
      return (
        <Sequence key={s.clip} from={starts[i]} durationInFrames={dur}>
          <OffthreadVideo src={staticFile(`vibe/${s.clip}.mp4`)} muted playbackRate={rate} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          <Audio src={staticFile(`vibe/voice/${s.voice}.mp3`)} />
          <Caption s={s} />
        </Sequence>
      );
    })}
    <div style={{ position: "absolute", right: 46, top: 96, fontFamily: REEL_FONT, fontSize: 24, fontWeight: 700, color: "rgba(255,255,255,0.8)", textShadow: "0 2px 6px rgba(0,0,0,0.7)" }}>
      @dadaria_ai
    </div>
  </AbsoluteFill>
);
