import { EdenMotionPoster, EDEN_FRAMES, EDEN_FPS } from "./eden/EdenMotionPoster";
import { MirrorChat, MirrorTracking, MirrorEvening, MirrorPatterns } from "./dec02/MirrorInserts";
import { Composition, Folder, staticFile } from "remotion";
import { Closeness90 } from "./closeness/Closeness90";
import { Closeness20 } from "./closeness/Closeness20";
import { Closeness30 } from "./closeness/Closeness30";
import { Closeness60 } from "./closeness/Closeness60";
import { Closeness120 } from "./closeness/Closeness120";
import { TenfoldTest, TENFOLD_TEST_FRAMES } from "./tenfold/TenfoldTest";
import { OpusLifehack, OPUS_FRAMES } from "./tenfold/OpusLifehack";
import { Blog15k, BLOG_FRAMES } from "./tenfold/Blog15k";
import { EtotClip, etotFrames, type EtotPlan } from "./etot/EtotClip";
import { FontSheet } from "./etot/FontSheet";
import etot04 from "./etot/plan04.json";
import { RusuTalk, rusuFrames, type RusuPlan } from "./rusu/RusuTalk";
import rusuOpus from "./rusu/rusu-opus.json";
import { UgcReel, ugcFrames, type UgcPlan } from "./ugc/UgcReel";
import ugc1 from "./ugc/v1.json";
import paradoksDraft3 from "./ugc/paradoks-draft3.json";
import ugc2 from "./ugc/v2.json";
import ugc3 from "./ugc/v3.json";
import ugc2Draft3 from "./ugc/v2-draft3.json";
import ugc3Draft3 from "./ugc/v3-draft3.json";
import ugc2Draft4 from "./ugc/v2-draft4.json";
import ugc3Draft4 from "./ugc/v3-draft4.json";
import { TENFOLD_BATCH } from "./tenfold/registry";
import { TenfoldTalk, tenfoldFrames } from "./tenfold/TenfoldTalk";
import {
  CaptionedVideo,
  calculateCaptionedVideoMetadata,
  captionedVideoSchema,
} from "./CaptionedVideo";
import { FontKey } from "./fonts";
import { FontLab } from "./FontLab";
import { FontLab80 } from "./FontLab80";
import { calculateReel80Metadata, Reel80, reel80Schema } from "./reel80/Reel80";
import { ReelMemes } from "./reel80/ReelMemes";
import { LyovaFull, LYOVA_FULL_FRAMES } from "./lyova/LyovaFull";
import { LyovaGarage, LYOVA_GARAGE_FRAMES } from "./lyova/LyovaGarage";
import { LyovaMinute, LYOVA_MINUTE_FRAMES } from "./lyova/LyovaMinute";
import { PuppetDialog } from "./mult/PuppetDialog";
import { GUIDE3_FRAMES, PaperGuide3 } from "./mult/PaperGuide3";
import { GUIDE_FRAMES, PaperGuide } from "./mult/PaperGuide";
import { PaperDialog } from "./mult/PaperDialog";
import { PuppetDialog2 } from "./mult/PuppetDialog2";
import { VoxelDialog } from "./mult/VoxelDialog";
import { BLENDER_DIALOG_FRAMES, BlenderDialog } from "./mult/BlenderDialog";
import { BLENDER_DIALOG2_FRAMES, BlenderDialog2 } from "./mult/BlenderDialog2";
import { BLENDER_DIALOG3_FRAMES, BlenderDialog3 } from "./mult/BlenderDialog3";
import { VIBE_FRAMES, VibeReel } from "./vibe/VibeReel";
import { WHATIF_FPS, WHATIF_FRAMES, WhatIfClaude } from "./whatif/WhatIfClaude";
import { LIFT_FRAMES, LiftReel } from "./lift/LiftReel";
import { BeforeAfter, BEFORE_AFTER_FRAMES } from "./demo/BeforeAfter";
import { HowTo, HOWTO_FRAMES } from "./demo/HowTo";
import { HowToMin, HOWTO_MIN_FRAMES } from "./demo/HowToMin";
import { HowToDyn } from "./demo/HowToDyn";
import { TutorFormat } from "./demo/TutorFormat";
import howtoGirl from "./data/howto-voice.json";
import howtoGoblin from "./data/howto-voice-goblin.json";
import { CryptoV1Memes, CryptoV2Korea } from "./crypto/CryptoFeb";
import { HookReel, HOOK_FPS, HOOK_FRAMES } from "./crypto/HookReel";
import { NataProba, NATA_FPS, NATA_PROBA_FRAMES } from "./nata/NataProba";
import { NataFull, NATA_FULL_FRAMES } from "./nata/NataFull";
import { B1, B1_FRAMES } from "./nata/B1";
import { Yes, YES_FRAMES } from "./nata/Yes";
import { Vtoraya, V2_FRAMES } from "./nata/Vtoraya";
import { T1, T1_FRAMES } from "./nata/T1";
import { F1, F1_FRAMES, S1, S1_FRAMES, H1, H1_FRAMES, K1, K1_FRAMES, L1, L1_FRAMES } from "./free/Reels";
import { T2, T2_FRAMES } from "./nata/T2";
import { T3, T3_FRAMES } from "./nata/T3";
import { T4, T4_FRAMES } from "./nata/T4";
import { Mono3, MONO3_FRAMES } from "./nata/Mono3";
import { Mono4, MONO4_FRAMES } from "./nata/Mono4";
import { Mono5, MONO5_FRAMES } from "./nata/Mono5";
import { B2, B2_FRAMES } from "./nata/B2";
import { B3, B3_FRAMES } from "./nata/B3";
import { FeedReel, FEED_FPS, FEED_FRAMES } from "./feed/FeedReel";
import { UltraReel } from "./ultra/UltraReel";
import { VladReel, VLAD_FPS, VLAD_FRAMES } from "./ultra/vlad/VladReel";
import { VladV3, VLAD_V3_FRAMES } from "./ultra/vlad/VladV3";
import { PhoneVariants } from "./ultra/vlad/PhoneVariants";
import { VladFinal, VLAD_FINAL_FRAMES } from "./ultra/vlad/VladFinal";
import { WalkReel, WALK_FPS, WALK_FRAMES } from "./ultra/walk/WalkReel";
import { PlaneTest, PLANE_TEST_FRAMES } from "./ultra/PlaneTest";
import { ULTRA_FPS, ULTRA_FRAMES } from "./ultra/timing";
import { PlanId } from "./scenes/plans";
import { LayoutName } from "./tokens/layout";
import { ThemeName } from "./tokens/theme";

// Each <Composition> is an entry in the sidebar!

type VideoEntry = { id: string; file: string; plan: PlanId };

// Основные ролики: тёмная тема, раскладка "mix" (лицо на весь экран, на время вставок разрез).
const VIDEOS: readonly VideoEntry[] = [
  { id: "CaptionedVideo", file: "video.mp4", plan: "video1" },
  { id: "CaptionedVideo2", file: "video2.mp4", plan: "video2" },
  { id: "Slezy-8343", file: "s8343.mp4", plan: "s8343" },
  { id: "Slezy-8344", file: "s8344.mp4", plan: "s8344" },
  { id: "Slezy-8345", file: "s8345.mp4", plan: "s8345" },
  { id: "Slezy-8347", file: "s8347.mp4", plan: "s8347" },
  { id: "Slezy-8348", file: "s8348.mp4", plan: "s8348" },
  { id: "Slezy-8349", file: "s8349.mp4", plan: "s8349" },
];

// Эксперименты со стилем: новые темы и раскладки на двух роликах для сравнения.
const EXPERIMENT_VIDEOS: readonly { key: string; file: string; plan: PlanId }[] = [
  { key: "8343", file: "s8343.mp4", plan: "s8343" },
  { key: "8348", file: "s8348.mp4", plan: "s8348" },
];
const EXPERIMENT_THEMES: readonly ThemeName[] = ["sticker", "glass"];
const EXPERIMENT_LAYOUTS: readonly LayoutName[] = ["mix", "split", "overlay", "intro"];

type Extras = { design?: "classic" | "v2"; subtitleFont?: FontKey };

const makeComposition = (
  id: string,
  file: string,
  plan: PlanId,
  theme: ThemeName,
  layout: LayoutName,
  extras: Extras = {},
): React.ReactNode => (
  <Composition
    key={id}
    id={id}
    component={CaptionedVideo}
    calculateMetadata={calculateCaptionedVideoMetadata}
    schema={captionedVideoSchema}
    width={1080}
    height={1920}
    defaultProps={{
      src: staticFile(file),
      plan,
      theme,
      layout,
      design: extras.design ?? "classic",
      subtitleFont: extras.subtitleFont ?? "Evolventa",
      safeGuides: false,
    }}
  />
);

const buildMain = (): React.ReactNode[] =>
  VIDEOS.map((video) => makeComposition(video.id, video.file, video.plan, "dark", "mix"));

const buildClassic = (): React.ReactNode[] =>
  VIDEOS.map((video) =>
    makeComposition(`Classic-${video.id}`, video.file, video.plan, "dark", "split"),
  );

const buildExperiments = (): React.ReactNode[] => {
  const items: React.ReactNode[] = [];
  for (const video of EXPERIMENT_VIDEOS) {
    for (const theme of EXPERIMENT_THEMES) {
      for (const layout of EXPERIMENT_LAYOUTS) {
        items.push(
          makeComposition(
            `${video.key}-${theme}-${layout}`,
            video.file,
            video.plan,
            theme,
            layout,
          ),
        );
      }
    }
  }
  return items;
};

// Песочница: один ролик (8348) в новом оформлении; здесь обкатываем субтитры, шрифт и рамки Instagram.
const buildSandbox = (): React.ReactNode[] => [
  makeComposition("Sandbox-sticker-mix", "s8348.mp4", "sb8348", "sticker", "mix", {
    design: "v2",
    subtitleFont: "Onest",
  }),
  makeComposition("Sandbox-glass-mix", "s8348.mp4", "sb8348", "glass", "mix", {
    design: "v2",
    subtitleFont: "Onest",
  }),
];

// Остальные ролики в новом формате: тема "Стикер", раскладка mix, оформление v2.
const NEW_FORMAT: readonly { id: string; file: string; plan: PlanId }[] = [
  { id: "New-8343", file: "s8343.mp4", plan: "sb8343" },
  { id: "New-8344", file: "s8344.mp4", plan: "sb8344" },
  { id: "New-8345", file: "s8345.mp4", plan: "sb8345" },
  { id: "New-8347", file: "s8347.mp4", plan: "sb8347" },
  { id: "New-8349", file: "s8349.mp4", plan: "sb8349" },
];

const buildNewFormat = (): React.ReactNode[] =>
  NEW_FORMAT.map((video) =>
    makeComposition(video.id, video.file, video.plan, "sticker", "mix", {
      design: "v2",
      subtitleFont: "Onest",
    }),
  );

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="EdenMotionPoster" component={EdenMotionPoster} durationInFrames={EDEN_FRAMES} fps={EDEN_FPS} width={1080} height={1920} />
      <Composition id="Closeness90" component={Closeness90} width={1920} height={1080} fps={30} durationInFrames={2700} />
      <Composition id="Closeness120" component={Closeness120} width={1280} height={720} fps={30} durationInFrames={3540} />
      <Composition id="Closeness60" component={Closeness60} width={1280} height={720} fps={30} durationInFrames={1800} />
      <Composition id="Closeness30" component={Closeness30} width={1280} height={720} fps={30} durationInFrames={900} />
      <Composition id="Closeness20" component={Closeness20} width={1280} height={720} fps={30} durationInFrames={600} />
      <Composition id="Vlad-V3" component={VladV3} width={1080} height={1920} fps={30} durationInFrames={VLAD_V3_FRAMES} defaultProps={{ draft: false, num400: "chat" as const }} />
      <Composition id="Phone-Variants" component={PhoneVariants} width={1080} height={1920} fps={30} durationInFrames={60} defaultProps={{ variant: 1 }} />
      <Composition id="Feed-Reel" component={FeedReel} width={1080} height={1920} fps={FEED_FPS} durationInFrames={FEED_FRAMES} />
      <Composition id="Vlad-Final" component={VladFinal} width={1080} height={1920} fps={30} durationInFrames={VLAD_FINAL_FRAMES} />
      <Composition
        id="Ultra-Vlad"
        component={VladReel}
        width={1080}
        height={1920}
        fps={VLAD_FPS}
        durationInFrames={VLAD_FRAMES}
      />
      <Folder name="Ultra-tests">
        <Composition
          id="Ultra-Walk"
          component={WalkReel}
          width={1080}
          height={1920}
          fps={WALK_FPS}
          durationInFrames={WALK_FRAMES}
        />
        <Composition
          id="Ultra-PlaneTest"
          component={PlaneTest}
          width={1080}
          height={1920}
          fps={ULTRA_FPS}
          durationInFrames={PLANE_TEST_FRAMES}
        />
        <Composition
          id="Ultra-Montage"
          component={UltraReel}
          width={1080}
          height={1920}
          fps={ULTRA_FPS}
          durationInFrames={ULTRA_FRAMES}
        />
      </Folder>
      <Folder name="Crypto-Test">
        <Composition
          id="Crypto-Reel"
          component={ReelMemes}
          calculateMetadata={calculateReel80Metadata}
          schema={reel80Schema}
          width={1080}
          height={1920}
          defaultProps={{ src: staticFile("crypto1.mp4") }}
        />
        <Composition
          id="Crypto-V1-Memes"
          component={CryptoV1Memes}
          calculateMetadata={calculateReel80Metadata}
          schema={reel80Schema}
          width={1080}
          height={1920}
          defaultProps={{ src: staticFile("crypto1.mp4") }}
        />
        <Composition
          id="Crypto-V2-Korea"
          component={CryptoV2Korea}
          calculateMetadata={calculateReel80Metadata}
          schema={reel80Schema}
          width={1080}
          height={1920}
          defaultProps={{ src: staticFile("crypto1.mp4") }}
        />
        <Composition id="Crypto-Hook" component={HookReel} width={720} height={1280} fps={HOOK_FPS} durationInFrames={HOOK_FRAMES} />
      </Folder>
      <Folder name="Etot">
        <Composition id="Etot-Clip" component={EtotClip} width={1080} height={1920} fps={30} durationInFrames={etotFrames(etot04 as unknown as EtotPlan)} defaultProps={{ plan: etot04 as unknown as EtotPlan }} calculateMetadata={({ props }) => ({ durationInFrames: etotFrames(props.plan as EtotPlan) })} />
        <Composition id="Etot-FontSheet" component={FontSheet} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ bg: "etot/fontsheet-bg.jpg" }} />
        <Composition id="Etot-Clip04" component={EtotClip} width={1080} height={1920} fps={30} durationInFrames={etotFrames(etot04 as unknown as EtotPlan)} defaultProps={{ plan: etot04 as unknown as EtotPlan }} />
      </Folder>
      <Folder name="Rusu">
        <Composition id="Rusu-Opus" component={RusuTalk} width={1080} height={1920} fps={30} durationInFrames={rusuFrames(rusuOpus as unknown as RusuPlan)} defaultProps={{ plan: rusuOpus as unknown as RusuPlan }} />
      </Folder>
      <Folder name="UGC">
        {([paradoksDraft3, ugc2Draft3, ugc3Draft3] as UgcPlan[]).map((plan, i) => (
          <Composition key={i} id={`UGC-${i + 1}-Draft3`} component={UgcReel} width={1080} height={1920} fps={30}
            durationInFrames={ugcFrames(plan)} defaultProps={{ plan }} />
        ))}
        {([ugc2Draft4, ugc3Draft4] as UgcPlan[]).map((plan, i) => (
          <Composition key={i} id={`UGC-${i + 2}-Draft4`} component={UgcReel} width={1080} height={1920} fps={30}
            durationInFrames={ugcFrames(plan)} defaultProps={{ plan }} />
        ))}
        {([ugc1, ugc2, ugc3] as UgcPlan[]).map((plan, i) => (
          <Composition key={i} id={`UGC-${i + 1}`} component={UgcReel} width={1080} height={1920} fps={30} durationInFrames={ugcFrames(plan)} defaultProps={{ plan }} />
        ))}
      </Folder>
      <Folder name="Tenfold">
        <Composition id="Tenfold-Test" component={TenfoldTest} width={1080} height={1920} fps={30} durationInFrames={TENFOLD_TEST_FRAMES} />
        <Composition id="Tenfold-Opus" component={OpusLifehack} width={1080} height={1920} fps={30} durationInFrames={OPUS_FRAMES} />
        <Composition id="Tenfold-Blog" component={Blog15k} width={1080} height={1920} fps={30} durationInFrames={BLOG_FRAMES} />
        {TENFOLD_BATCH.map(({ id, plan }) => (
          <Composition key={id} id={id} component={TenfoldTalk} width={1080} height={1920} fps={30} durationInFrames={tenfoldFrames(plan)} defaultProps={{ plan }} />
        ))}
      </Folder>
      <Folder name="Nata">
        <Composition id="Nata-Proba" component={NataProba} width={1080} height={1920} fps={NATA_FPS} durationInFrames={NATA_PROBA_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Nata-Full" component={NataFull} width={1080} height={1920} fps={NATA_FPS} durationInFrames={NATA_FULL_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Free-S1" component={S1} width={1080} height={1920} fps={30} durationInFrames={S1_FRAMES} />
        <Composition id="Free-H1" component={H1} width={1080} height={1920} fps={30} durationInFrames={H1_FRAMES} />
        <Composition id="Free-K1" component={K1} width={1080} height={1920} fps={30} durationInFrames={K1_FRAMES} />
        <Composition id="Free-L1" component={L1} width={1080} height={1920} fps={30} durationInFrames={L1_FRAMES} />
        <Composition id="Free-F1" component={F1} width={1080} height={1920} fps={30} durationInFrames={F1_FRAMES} />
        <Composition id="Tretya-1" component={T1} width={1080} height={1920} fps={NATA_FPS} durationInFrames={T1_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Tretya-2" component={T2} width={1080} height={1920} fps={NATA_FPS} durationInFrames={T2_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Tretya-3" component={T3} width={1080} height={1920} fps={NATA_FPS} durationInFrames={T3_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Tretya-4" component={T4} width={1080} height={1920} fps={NATA_FPS} durationInFrames={T4_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Vtoraya-2" component={Mono3} width={1080} height={1920} fps={NATA_FPS} durationInFrames={MONO3_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Vtoraya-3" component={Mono4} width={1080} height={1920} fps={NATA_FPS} durationInFrames={MONO4_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Vtoraya-4" component={Mono5} width={1080} height={1920} fps={NATA_FPS} durationInFrames={MONO5_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Vtoraya-1" component={Vtoraya} width={1080} height={1920} fps={NATA_FPS} durationInFrames={V2_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Yes-1" component={Yes} width={1080} height={1920} fps={NATA_FPS} durationInFrames={YES_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Batch28-1" component={B1} width={1080} height={1920} fps={NATA_FPS} durationInFrames={B1_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Batch28-2" component={B2} width={1080} height={1920} fps={NATA_FPS} durationInFrames={B2_FRAMES} defaultProps={{ draft: false }} />
        <Composition id="Batch28-3" component={B3} width={1080} height={1920} fps={NATA_FPS} durationInFrames={B3_FRAMES} defaultProps={{ draft: false }} />
      </Folder>
      <Folder name="Kids-Max">
        <Composition id="Lyova-Full" component={LyovaFull} width={1920} height={1080} fps={30} durationInFrames={LYOVA_FULL_FRAMES} />
        <Composition id="Lyova-Garage" component={LyovaGarage} width={1920} height={1080} fps={30} durationInFrames={LYOVA_GARAGE_FRAMES} />
        <Composition id="Lyova-Minute" component={LyovaMinute} width={1920} height={1080} fps={30} durationInFrames={LYOVA_MINUTE_FRAMES} />
      </Folder>
      <Folder name="Demo">
        <Composition id="BeforeAfter-Shlem" component={BeforeAfter} width={1080} height={1920} fps={30} durationInFrames={BEFORE_AFTER_FRAMES} />
        <Composition id="HowTo-Claude-Montage" component={HowTo} width={1080} height={1920} fps={30} durationInFrames={HOWTO_FRAMES} />
        <Composition id="HowTo-Min" component={HowToMin} width={1080} height={1920} fps={30} durationInFrames={HOWTO_MIN_FRAMES} />
        <Composition id="HowTo-Dyn-Girl" component={HowToDyn} width={1080} height={1920} fps={30} durationInFrames={howtoGirl.frames} defaultProps={{ voice: howtoGirl, wav: "howto/voice.wav" }} />
        <Composition id="Tutor-Girl" component={TutorFormat} width={1080} height={1920} fps={30} durationInFrames={howtoGirl.frames} defaultProps={{ voice: howtoGirl, wav: "howto/voice.wav" }} />
        <Composition id="Tutor-Goblin" component={TutorFormat} width={1080} height={1920} fps={30} durationInFrames={howtoGoblin.frames} defaultProps={{ voice: howtoGoblin, wav: "howto/voice-goblin.wav" }} />
        <Composition id="HowTo-Dyn-Goblin" component={HowToDyn} width={1080} height={1920} fps={30} durationInFrames={howtoGoblin.frames} defaultProps={{ voice: howtoGoblin, wav: "howto/voice-goblin.wav" }} />
      </Folder>
      <Folder name="Reels-Church">
        <Composition
          id="Church-Memes"
          component={ReelMemes}
          calculateMetadata={calculateReel80Metadata}
          schema={reel80Schema}
          width={1080}
          height={1920}
          defaultProps={{ src: staticFile("church.mp4") }}
        />
        <Composition
          id="Vlad-Reel"
          component={ReelMemes}
          calculateMetadata={calculateReel80Metadata}
          schema={reel80Schema}
          width={1080}
          height={1920}
          defaultProps={{ src: staticFile("vlad1.mp4") }}
        />
        <Composition
          id="Proba2-80"
          component={Reel80}
          calculateMetadata={calculateReel80Metadata}
          schema={reel80Schema}
          width={1080}
          height={1920}
          defaultProps={{ src: staticFile("p2all.mp4") }}
        />
      </Folder>
      <Folder name="What-if">
        <Composition id="WhatIf-claude-president" component={WhatIfClaude} width={1080} height={1920} fps={WHATIF_FPS} durationInFrames={WHATIF_FRAMES} />
      </Folder>
      <Folder name="Dec02-Mirror">
        <Composition id="Dec02-MirrorChat" component={MirrorChat} width={1080} height={1920} fps={30} durationInFrames={120} />
        <Composition id="Dec02-MirrorTracking" component={MirrorTracking} width={1080} height={1920} fps={30} durationInFrames={120} />
        <Composition id="Dec02-MirrorEvening" component={MirrorEvening} width={1080} height={1920} fps={30} durationInFrames={105} />
        <Composition id="Dec02-MirrorPatterns" component={MirrorPatterns} width={1080} height={1920} fps={30} durationInFrames={120} />
      </Folder>
      <Folder name="Archive">
        <Folder name="Mult-tests">
          <Composition id="Mult-voxel-test" component={VoxelDialog} width={1080} height={1920} fps={30} durationInFrames={240} />
          <Composition id="Mult-puppet-test" component={PuppetDialog} width={1080} height={1920} fps={30} durationInFrames={330} />
          <Composition id="Mult-puppet-v2" component={PuppetDialog2} width={1080} height={1920} fps={30} durationInFrames={330} />
          <Composition id="Mult-paper-test" component={PaperDialog} width={1080} height={1920} fps={30} durationInFrames={400} />
          <Composition id="Mult-guide" component={PaperGuide} width={1080} height={1920} fps={30} durationInFrames={GUIDE_FRAMES} />
          <Composition id="Mult-guide3" component={PaperGuide3} width={1080} height={1920} fps={30} durationInFrames={GUIDE3_FRAMES} />
          <Composition id="Mult-blender-dialog" component={BlenderDialog} width={1080} height={1920} fps={30} durationInFrames={BLENDER_DIALOG_FRAMES} />
          <Composition id="Mult-blender-dialog2" component={BlenderDialog2} width={1080} height={1920} fps={30} durationInFrames={BLENDER_DIALOG2_FRAMES} />
          <Composition id="Mult-blender-dialog3" component={BlenderDialog3} width={1080} height={1920} fps={30} durationInFrames={BLENDER_DIALOG3_FRAMES} />
          <Composition id="Vibe-reel" component={VibeReel} width={1080} height={1920} fps={30} durationInFrames={VIBE_FRAMES} />
          <Composition id="Lift-reel" component={LiftReel} width={1080} height={1920} fps={30} durationInFrames={LIFT_FRAMES} />
        </Folder>
        <Folder name="Sandbox">{buildSandbox()}</Folder>
        <Folder name="New-format">{buildNewFormat()}</Folder>
        <Folder name="Fonts">
          <Composition id="FontLab80" component={FontLab80} durationInFrames={1} fps={30} width={1080} height={1920} />
          <Composition id="FontLab" component={FontLab} durationInFrames={1} fps={30} width={1080} height={1920} />
        </Folder>
        <Folder name="Old-videos">{buildMain()}</Folder>
        <Folder name="Classic-split">{buildClassic()}</Folder>
        <Folder name="Experiments-style">{buildExperiments()}</Folder>
      </Folder>
    </>
  );
};
