// Текстовая основа Ультра: фразы по словам + светлая антиква для смысловых акцентов.
import React from "react";
import { cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Inter";

export type UltraWord = { text: string; from: number; to: number };
export type UltraPhrase = { from: number; to: number; words: UltraWord[] };
export type UltraAccent = { from: number; to: number; text: string; top?: number };
export type UltraTextPlan = { phrases: UltraPhrase[]; accents: UltraAccent[]; color?: string; accTop?: number };  // accTop: высота акцентов (17.11 «очки»: 0.565 садится на подбородок — rule:0108)
let fontReady: Promise<FontFace> | undefined;

// accentsOnly: ЮДЖИСИ со своими подписями берёт только акценты антиквой (её заказ 15.11: ключевые слова шрифтом заголовка везде)
// top — высота строки фраз (доля кадра); 16.11 её правка «Дананг»: на исходнике выше (там место), на вставках — 0,68
export const UltraCaptions: React.FC<{ plan: UltraTextPlan; accentsOnly?: boolean; top?: number }> = ({ plan, accentsOnly, top = 0.68 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const [handle] = React.useState(() => delayRender("Anticva for Ultra captions"));
  const [body] = React.useState(() => loadFont("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] }).fontFamily);
  React.useEffect(() => {
    fontReady ??= new FontFace("UltraAnticva", `url(${staticFile("yt/fonts/Anticva-Regular.otf")})`).load();
    fontReady.then((font) => { document.fonts.add(font); continueRender(handle); }).catch(cancelRender);
  }, [handle]);
  const accent = plan.accents.find((a) => t >= a.from && t < a.to);
  // 16.11 «Дананг» 2:02: подпись не повторяет ключевую фразу на экране («Всё остальное» над «Всё остальное не дешевле») — rule:0109
  const low = (x: string) => x.toLowerCase().replace(/[^a-zа-яё\s]/gi, " ").split(/\s+/).filter(Boolean);
  const spoken = accentsOnly ? undefined : plan.phrases.find((p) => t >= p.from && t < p.to);
  const accWords = accent ? new Set(low(accent.text)) : undefined;
  const sw = spoken ? low(spoken.words.map((w) => w.text).join(" ")) : [];
  const phrase = spoken && accWords && sw.length && sw.filter((w) => accWords.has(w)).length / sw.length >= 0.6 ? undefined : spoken;  // ≥ 60 % слов — та же мысль
  const ease = (start: number) => interpolate(t - start, [0, 3 / fps], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const total = phrase?.words.map((w) => w.text).join(" ").length ?? 0;
  const half = phrase && total > 27 ? Math.ceil(phrase.words.length / 2) : -1;
  return <>
    {accent && <div style={{ position: "absolute", left: 80, right: 120, top: (accent.top ?? plan.accTop ?? 0.565) * 1920,
      fontFamily: "UltraAnticva", fontSize: accent.top ? 88 : 74, fontWeight: 400, lineHeight: 1.06, textAlign: "center",
      color: plan.color ?? "#E8E4AD", letterSpacing: -1.4, opacity: ease(accent.from),
      filter: `blur(${(1 - ease(accent.from)) * 5}px)`, transform: `translateY(${(1 - ease(accent.from)) * 8}px)`,
      textShadow: "0 2px 8px rgba(0,0,0,.55)" }}>{accent.text}</div>}
    {phrase && <div style={{ position: "absolute", left: 80, right: 120, top: `${top * 100}%`, textAlign: "center", fontFamily: body,
      fontSize: 42, fontWeight: 400, lineHeight: 1.16, color: "#FFFFFF", letterSpacing: -1.1,
      textShadow: "0 1px 6px rgba(0,0,0,.75)" }}>
      {phrase.words.map((word, i) => <React.Fragment key={i}>
        {i === half && <br />}
        <span style={{ opacity: t + 0.055 >= word.from ? 1 : 0 }}>{word.text}{i + 1 < phrase.words.length ? " " : ""}</span>
      </React.Fragment>)}
    </div>}
  </>;
};
