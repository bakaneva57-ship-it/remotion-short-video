import React from "react";
import { AbsoluteFill, Audio, OffthreadVideo, staticFile } from "remotion";
import { Caption } from "@remotion/captions";
import captionsJson from "../../public/mult/blender-dialog/captions.json";
import cutsJson from "../../public/mult/blender-dialog/cuts.json";
import { REEL_FONT } from "../reel80/font";
import { KineticText } from "../reel80/KineticText";
import { buildPhrases, Phrase } from "../reel80/phrases";
import { Music, SFX, Sfx, VOLUME } from "../reel80/sound";

// Мульт-диалог из Blender (блочные 3D-персонажи по фото, scripts: Blender-проект «красная_машина»).
// Blender отдаёт чистое видео (персонажи выше, внизу пустой стол под текст); субтитры, звук и склейки собирает Remotion.
// Сценарий и озвучка: Fish Audio («Старый гоблин» и «Girl»), тайминги слов: GigaAM (scripts/make_blender_dialog_data.py).
export const BLENDER_DIALOG_FRAMES: number = cutsJson.frames;

const SHOCK_FRAME = 236; // девушка в шоке на «Я удалил вторую»
const LONG_WORD = 14; // слово длиннее не влезает в 950 px крупным шрифтом (имя папки production-old-НЕ-УДАЛЯТЬ)

const phrases = buildPhrases(captionsJson as Caption[], 6);
const isLong = (p: Phrase): boolean => [...p.small, ...p.big].some((w) => w.text.length > LONG_WORD);
const NORMAL = phrases.filter((p) => !isLong(p));
const LONG = phrases.filter(isLong);

export const BlenderDialog: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#05071a" }}>
    <OffthreadVideo src={staticFile("mult/blender-dialog/blender.mp4")} muted style={{ width: "100%", height: "100%" }} />
    {/* затемнение под субтитрами, чтобы читались на столе */}
    <AbsoluteFill
      style={{ background: "linear-gradient(to bottom, rgba(5,3,20,0) 0%, rgba(5,3,20,0) 52%, rgba(5,3,20,0.55) 60%, rgba(5,3,20,0.55) 76%, rgba(5,3,20,0) 86%)" }}
    />
    <AbsoluteFill style={{ ["--r80-font" as string]: REEL_FONT }}>
      <KineticText phrases={NORMAL} top={1100} />
      <KineticText phrases={LONG} top={1125} scale={0.56} />
    </AbsoluteFill>
    {cutsJson.cuts.slice(1).map((c) => (
      <Sfx key={c} src={SFX.whoosh} volume={VOLUME.whoosh} atFrame={c} maxFrames={20} />
    ))}
    <Sfx src={SFX.alert} volume={VOLUME.alert} atFrame={SHOCK_FRAME} maxFrames={22} />
    <Music durationInFrames={BLENDER_DIALOG_FRAMES} dips={[]} />
    <Audio src={staticFile("mult/blender-dialog/dialog.wav")} />
  </AbsoluteFill>
);
