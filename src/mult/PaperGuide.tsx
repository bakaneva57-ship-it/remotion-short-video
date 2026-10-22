import React from "react";
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import dialog from "../data/mult-dialog4.json";
import { REEL_FONT } from "../reel80/font";
import { Music, SFX, Sfx } from "../reel80/sound";
import { Body, Head } from "./PaperDialog";
import { MemoryCard, SizeTag } from "./cardboard";
import { AdultFolder, AngryCard, BeforeAfter, ClockCard, CtaCard, FolderGroups, GeniusBadge, MessageCard, PickList, ScanCard, SecretFolder } from "./cardboard2";

// Гайд-шутка «Как очистить память»: бумажные герои, реплики озвучены Fish Audio, реквизит из картона под каждый момент.
export const GUIDE_FRAMES = dialog.frames + 20;
const FPS = 30;
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
type Who = "hero" | "claude";

type Seg =
  | { readonly w: number; readonly kind: "wide"; readonly hero: string; readonly claude: string; readonly zoom?: number }
  | { readonly w: number; readonly kind: "head"; readonly who: Who; readonly emotion: string };
type Prop = { readonly from: number; readonly to: number; readonly id: string; readonly sfx?: string };

// Что показываем на каждой реплике: планы (доли реплики) и реквизит (доли реплики, может выходить за 1)
const PLAN: readonly { readonly segs: readonly Seg[]; readonly props: readonly Prop[] }[] = [
  { segs: [{ w: 0.5, kind: "wide", hero: "point", claude: "cross", zoom: 1.05 }, { w: 0.5, kind: "head", who: "hero", emotion: "angry" }], props: [{ from: 0.1, to: 0.85, id: "clock" }] },
  { segs: [{ w: 1, kind: "head", who: "claude", emotion: "sad" }], props: [{ from: 0.05, to: 1.4, id: "memory" }] },
  { segs: [{ w: 0.45, kind: "wide", hero: "cross", claude: "hip" }, { w: 0.55, kind: "head", who: "hero", emotion: "smirk" }], props: [{ from: 0.5, to: 1.05, id: "scan" }] },
  { segs: [{ w: 0.4, kind: "head", who: "claude", emotion: "smirk" }, { w: 0.6, kind: "wide", hero: "shrug", claude: "point" }], props: [{ from: 0.35, to: 1.05, id: "groups" }] },
  { segs: [{ w: 1, kind: "head", who: "hero", emotion: "shock" }], props: [] },
  { segs: [{ w: 0.5, kind: "wide", hero: "stand", claude: "point" }, { w: 0.5, kind: "head", who: "claude", emotion: "grin" }], props: [{ from: 0.1, to: 1.05, id: "pick" }] },
  { segs: [{ w: 1, kind: "head", who: "hero", emotion: "grin" }], props: [{ from: 0.1, to: 1.1, id: "adult" }] },
  { segs: [{ w: 1, kind: "wide", hero: "point", claude: "hip", zoom: 1.06 }], props: [{ from: 0.05, to: 1.1, id: "secret" }] },
  { segs: [{ w: 1, kind: "head", who: "hero", emotion: "angry" }], props: [{ from: 0, to: 1.0, id: "angry", sfx: "alert" }] },
  { segs: [{ w: 0.45, kind: "head", who: "claude", emotion: "smirk" }, { w: 0.55, kind: "wide", hero: "cross", claude: "thumbs" }], props: [{ from: 0.15, to: 1.05, id: "message" }] },
  { segs: [{ w: 1, kind: "head", who: "hero", emotion: "shock" }], props: [{ from: 0, to: 1.0, id: "q40" }] },
  { segs: [{ w: 1, kind: "wide", hero: "shrug", claude: "hip", zoom: 1.05 }], props: [{ from: 0.05, to: 1.08, id: "after", sfx: "toggle" }] },
  { segs: [{ w: 1, kind: "wide", hero: "joy", claude: "thumbs", zoom: 1.08 }], props: [{ from: 0, to: 1.1, id: "genius", sfx: "whoosh" }] },
  { segs: [{ w: 0.4, kind: "wide", hero: "joy", claude: "point" }, { w: 0.6, kind: "head", who: "claude", emotion: "grin" }], props: [{ from: 0.1, to: 1.5, id: "cta", sfx: "click" }] },
];

type Shot = { readonly from: number; readonly to: number; readonly seg: Seg };
type PropWin = { readonly at: number; readonly until: number; readonly id: string; readonly sfx?: string };
const build = (): { shots: Shot[]; props: PropWin[] } => {
  const shots: Shot[] = [];
  const props: PropWin[] = [];
  const total = GUIDE_FRAMES / FPS;
  dialog.lines.forEach((l, i) => {
    const start = i === 0 ? 0 : l.start - 0.1;
    const end = i + 1 < dialog.lines.length ? dialog.lines[i + 1].start - 0.1 : total;
    const span = end - start;
    const plan = PLAN[i];
    const sum = plan.segs.reduce((n, s) => n + s.w, 0);
    let acc = start;
    for (const seg of plan.segs) {
      const d = (span * seg.w) / sum;
      shots.push({ from: acc, to: acc + d, seg });
      acc += d;
    }
    for (const p of plan.props) {
      props.push({ at: start + span * p.from, until: start + span * p.to, id: p.id, sfx: p.sfx });
    }
  });
  return { shots, props };
};
const { shots: SHOTS, props: PROPS } = build();

const KEY: Record<string, string> = { "5": "#ffd23f", "ох*рел?": "#ff5a4d", "г*вно.": "#ff5a4d", "г*вна": "#ff5a4d", "40": "#ffd23f", "13": "#ffd23f", "18+": "#ff5a4d", "голыми": "#ff5a4d", "тайную": "#ffd23f", "корзину,": "#ffd23f", "гений,": "#ffd23f", "гайд": "#ffd23f", "описании": "#ffd23f" };
const Caption: React.FC<{ readonly t: number }> = ({ t }) => {
  const line = dialog.lines.find((l) => t >= l.start && t < l.end + 0.2);
  if (!line) return null;
  const words = line.text.split(" ");
  const total = words.reduce((n, w) => n + w.length + 2, 0);
  let acc = 0;
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 1400, textAlign: "center", fontFamily: REEL_FONT, fontWeight: 800, fontSize: 70, textTransform: "uppercase", lineHeight: 1.1 }}>
      {words.map((w, i) => {
        const at = line.start + ((line.end - line.start) * acc) / total;
        acc += w.length + 2;
        const key = KEY[w.toLowerCase()];
        const pop = interpolate(t - at, [0, 0.12], [1.25, 1], clamp);
        return (
          <span key={i} style={{ display: "inline-block", marginRight: 12, opacity: t >= at ? 1 : 0, color: key ?? "#fff", transform: `scale(${pop})`, textShadow: "0 5px 0 rgba(0,0,0,0.6), 0 0 30px rgba(0,0,0,0.7)", WebkitTextStroke: "2px rgba(0,0,0,0.55)" }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

const renderProp = (p: PropWin): React.ReactNode => {
  const w = { at: p.at, until: p.until };
  switch (p.id) {
    case "clock": return <ClockCard {...w} label="5 ЧАСОВ" />;
    case "memory": return <MemoryCard {...w} />;
    case "scan": return <ScanCard {...w} />;
    case "groups": return <FolderGroups {...w} />;
    case "pick": return <PickList {...w} />;
    case "adult": return <AdultFolder {...w} />;
    case "secret": return <SecretFolder {...w} />;
    case "angry": return <AngryCard {...w} />;
    case "message": return <MessageCard {...w} />;
    case "q40": return <SizeTag {...w} label="40 ГБ?" />;
    case "after": return <BeforeAfter {...w} />;
    case "genius": return <GeniusBadge {...w} />;
    case "cta": return <CtaCard {...w} />;
    default: return null;
  }
};

export const PaperGuide: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / FPS;
  const shot = SHOTS.find((s) => t >= s.from && t < s.to) ?? SHOTS[SHOTS.length - 1];
  const seg = shot.seg;
  const since = (t - shot.from) * FPS;
  const active = dialog.lines.find((l) => t >= l.start - 0.05 && t < l.end + 0.1);
  const flash = interpolate(since, [0, 2], [0.3, 0], clamp);
  const isHead = seg.kind === "head";
  const bgScale = (isHead ? 1.55 : 1.04) + interpolate(since, [0, 60], [0, 0.06], clamp);
  const heroEnter = spring({ frame, fps, config: { damping: 12, stiffness: 110 } });
  const claudeEnter = spring({ frame: frame - 6, fps, config: { damping: 12, stiffness: 110 } });
  const room = isHead && seg.who === "claude" ? "roomB" : "roomA";

  return (
    <AbsoluteFill style={{ backgroundColor: "#120d08", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${bgScale})`, transformOrigin: isHead ? (seg.who === "hero" ? "30% 45%" : "68% 45%") : "50% 60%", filter: isHead ? "blur(7px) brightness(0.55)" : "brightness(0.9)" }}>
        <Img src={staticFile(`mult/paper/${room}.jpg`)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {seg.kind === "wide" ? (
        <AbsoluteFill style={{ transform: `scale(${seg.zoom ?? 1})`, transformOrigin: "50% 75%" }}>
          <Body who="hero" pose={seg.hero} left={50} width={720} frame={frame} speaking={active?.who === "hero"} enter={heroEnter} env={dialog.env} />
          <Body who="claude" pose={seg.claude} left={500} width={760} frame={frame} speaking={active?.who === "claude"} enter={claudeEnter} env={dialog.env} />
        </AbsoluteFill>
      ) : (
        <Head who={seg.who} emotion={seg.emotion} frame={frame} since={since} env={dialog.env} />
      )}
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      {PROPS.map((p, i) => (
        <React.Fragment key={i}>{renderProp(p)}</React.Fragment>
      ))}
      <Caption t={t} />
      {PROPS.map((p, i) => (
        <Sfx key={i} src={SFX[(p.sfx ?? "popWhoosh") as keyof typeof SFX]} volume={p.sfx === "alert" ? 0.32 : 0.28} atFrame={Math.round(p.at * FPS)} maxFrames={22} />
      ))}
      <Music durationInFrames={GUIDE_FRAMES} dips={[]} />
      <Audio src={staticFile("mult/dialog4.wav")} />
    </AbsoluteFill>
  );
};
