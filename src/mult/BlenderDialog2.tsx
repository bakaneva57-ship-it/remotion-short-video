import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, staticFile } from "remotion";
import { Caption } from "@remotion/captions";
import captionsJson from "../../public/mult/blender-dialog2/captions.json";
import cutsJson from "../../public/mult/blender-dialog2/cuts.json";
import dialogJson from "../../public/mult/blender-dialog2/dialog.json";
import { REEL_FONT } from "../reel80/font";
import { KineticText } from "../reel80/KineticText";
import { buildPhrases, Phrase } from "../reel80/phrases";
import { Music, SFX, Sfx, VOLUME } from "../reel80/sound";

// «Клод»: диалог из Blender, v2. Фон за каждым персонажем: комната с его фото (человек убран).
// Blender отдаёт чистое видео, субтитры, звук и склейки собирает Remotion (как в BlenderDialog).
// Сценарий: его «когда есть будем» → она спросила у Клода → «я что, с Клодом живу?» → «давай сконнектим наши Клоды» → оба в компьютерах.
export const BLENDER_DIALOG2_FRAMES: number = cutsJson.frames;

const FPS = 30;
const LONG_WORD = 14; // длиннее не влезает в 950 px крупным шрифтом
const lines = dialogJson.lines;
const lineAt = (i: number, frac: number): number => Math.round((lines[i].start + (lines[i].end - lines[i].start) * frac) * FPS);
const SHOCK_FRAME = lineAt(3, 0.7); // он в шоке на «Теперь да. Я без него не могу.»
const TYPING_START = Math.round((lines[lines.length - 1].end + 0.35) * FPS); // общий план: оба печатают
const TYPING_CLICKS = Array.from({ length: Math.floor((BLENDER_DIALOG2_FRAMES - TYPING_START - 14) / 5) }, (_, i) => TYPING_START + 14 + i * 5 + (i % 3));

const phrases = buildPhrases(captionsJson as Caption[], 6);
const isLong = (p: Phrase): boolean => [...p.small, ...p.big].some((w) => w.text.length > LONG_WORD);
const NORMAL = phrases.filter((p) => !isLong(p));
const LONG = phrases.filter(isLong);

export const BlenderDialog2: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#05071a" }}>
    <OffthreadVideo src={staticFile("mult/blender-dialog2/blender.mp4")} muted style={{ width: "100%", height: "100%" }} />
    {/* затемнение под субтитрами, чтобы читались на столе */}
    <AbsoluteFill
      style={{ background: "linear-gradient(to bottom, rgba(5,3,20,0) 0%, rgba(5,3,20,0) 52%, rgba(5,3,20,0.55) 60%, rgba(5,3,20,0.55) 76%, rgba(5,3,20,0) 86%)" }}
    />
    <AbsoluteFill style={{ ["--r80-font" as string]: REEL_FONT }}>
      <KineticText phrases={NORMAL} top={1100} />
      <KineticText phrases={LONG} top={1125} scale={0.56} />
    </AbsoluteFill>
    {[...cutsJson.cuts.slice(1), TYPING_START].map((c) => (
      <Sfx key={c} src={SFX.whoosh} volume={VOLUME.whoosh} atFrame={c} maxFrames={20} />
    ))}
    <Sfx src={SFX.alert} volume={VOLUME.alert} atFrame={SHOCK_FRAME} maxFrames={22} />
    {TYPING_CLICKS.map((c) => (
      <Sfx key={`k${c}`} src={SFX.click} volume={0.22} atFrame={c} maxFrames={6} />
    ))}
    <Music durationInFrames={BLENDER_DIALOG2_FRAMES} dips={[]} />
    <Audio src={staticFile("mult/blender-dialog2/dialog.wav")} />
  </AbsoluteFill>
);
