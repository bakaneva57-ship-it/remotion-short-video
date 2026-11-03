import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, staticFile } from "remotion";
import { Caption } from "@remotion/captions";
import captionsJson from "../../public/mult/blender-dialog3/captions.json";
import cutsJson from "../../public/mult/blender-dialog3/cuts.json";
import dialogJson from "../../public/mult/blender-dialog3/dialog.json";
import { REEL_FONT } from "../reel80/font";
import { KineticText } from "../reel80/KineticText";
import { buildPhrases, Phrase } from "../reel80/phrases";
import { Music, SFX, Sfx, VOLUME } from "../reel80/sound";

// «Клод-код»: диалог из Blender, v3. Фон за каждым персонажем из его фото; в конце они обнимаются (двойной план),
// на «Лимиты закончились» логотипы на ноутбуках краснеют. Blender отдаёт чистое видео, остальное собирает Remotion.
export const BLENDER_DIALOG3_FRAMES: number = cutsJson.frames;

const FPS = 30;
const LONG_WORD = 14; // длиннее не влезает в 950 px крупным шрифтом
const lines = dialogJson.lines;
const lineAt = (i: number, frac: number): number => Math.round((lines[i].start + (lines[i].end - lines[i].start) * frac) * FPS);
const HUG_LINE = 7; // «Ты точно реально. Я подтверждаю.»: он обнимает её на 55% реплики (как в create_dialogue.py)
const HUG_START = lineAt(HUG_LINE, 0.55);
const LIMITS_FRAME = Math.round(lines[HUG_LINE + 1].start * FPS); // «Лимиты закончились»: логотипы краснеют
const SHOCKS = [lineAt(2, 0.75), lineAt(4, 0.85)]; // он в шоке («мышление», «схожу с ума»)
const CUTS = [...cutsJson.cuts.filter((c) => c < HUG_START).slice(1), HUG_START]; // после объятия камера не переключается

const phrases = buildPhrases(captionsJson as Caption[], 6);
const isLong = (p: Phrase): boolean => [...p.small, ...p.big].some((w) => w.text.length > LONG_WORD);
const NORMAL = phrases.filter((p) => !isLong(p));
const LONG = phrases.filter(isLong);

export const BlenderDialog3: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#05071a" }}>
    <OffthreadVideo src={staticFile("mult/blender-dialog3/blender.mp4")} muted style={{ width: "100%", height: "100%" }} />
    {/* затемнение под субтитрами, чтобы читались на столе */}
    <AbsoluteFill
      style={{ background: "linear-gradient(to bottom, rgba(5,3,20,0) 0%, rgba(5,3,20,0) 52%, rgba(5,3,20,0.55) 60%, rgba(5,3,20,0.55) 76%, rgba(5,3,20,0) 86%)" }}
    />
    <AbsoluteFill style={{ ["--r80-font" as string]: REEL_FONT }}>
      <KineticText phrases={NORMAL} top={1100} />
      <KineticText phrases={LONG} top={1125} scale={0.56} />
    </AbsoluteFill>
    {CUTS.map((c) => (
      <Sfx key={c} src={SFX.whoosh} volume={VOLUME.whoosh} atFrame={c} maxFrames={20} />
    ))}
    {SHOCKS.map((c) => (
      <Sfx key={`s${c}`} src={SFX.alert} volume={0.25} atFrame={c} maxFrames={22} />
    ))}
    <Sfx src={SFX.swish} volume={0.35} atFrame={HUG_START} maxFrames={24} />
    <Sfx src={SFX.alert} volume={0.35} atFrame={LIMITS_FRAME} maxFrames={22} />
    <Music durationInFrames={BLENDER_DIALOG3_FRAMES} dips={[]} />
    <Audio src={staticFile("mult/blender-dialog3/dialog.wav")} />
  </AbsoluteFill>
);
