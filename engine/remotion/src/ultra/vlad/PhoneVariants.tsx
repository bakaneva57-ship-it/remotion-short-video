import React from "react";
import { AbsoluteFill, Img, OffthreadVideo, staticFile } from "remotion";
import { loadFont } from "@remotion/google-fonts/InterTight";

const { fontFamily } = loadFont("normal", { weights: ["800"], subsets: ["cyrillic", "latin"] });
const LIME = "#C8FF3D";
const INK = "#0C0C0E";

// Плоский мокап «старого айфона» (5S): без 3D, без логотипа, всё из CSS. Пропорции корпуса 640x1352.
const Phone: React.FC<{ h: number; x: number; y: number; rot: number; children: React.ReactNode }> = ({ h, x, y, rot, children }) => {
  const w = h * 0.474;
  const side = w * 0.053;
  const sw = w - side * 2;
  const sh = sw * 1.775;
  const top = h * 0.124;
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, transform: `rotate(${rot}deg)`, borderRadius: w * 0.14, background: "linear-gradient(145deg,#cfd2d8 0%,#7a7e86 40%,#3b3d42 100%)", padding: 4, boxShadow: "0 40px 70px rgba(0,0,0,0.6)" }}>
      <div style={{ position: "relative", width: "100%", height: "100%", borderRadius: w * 0.135, background: "#060607" }}>
        <div style={{ position: "absolute", left: "50%", top: h * 0.06, width: w * 0.17, height: w * 0.018, marginLeft: -w * 0.085, borderRadius: 10, background: "#1c1d20" }} />
        <div style={{ position: "absolute", left: "50%", top: h * 0.058, marginLeft: -w * 0.16, width: w * 0.03, height: w * 0.03, borderRadius: "50%", background: "#14161a", boxShadow: "inset 0 0 4px #2b3350" }} />
        <div style={{ position: "absolute", left: side - 4, top: top - 4, width: sw, height: sh, overflow: "hidden", background: "#000", borderRadius: 6 }}>{children}</div>
        <div style={{ position: "absolute", left: "50%", top: top - 4 + sh + (h - top - sh) / 2 - w * 0.06 - 4, marginLeft: -w * 0.06, width: w * 0.12, height: w * 0.12, borderRadius: "50%", border: `${Math.max(2, w * 0.006)}px solid #3a3c41`, background: "#0a0a0b" }} />
      </div>
    </div>
  );
};

const Vid: React.FC<{ f: string; from?: number }> = ({ f, from = 0 }) => (
  <OffthreadVideo src={staticFile(`vlad-ultra/ins/${f}`)} startFrom={from} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
);
const Photo: React.FC<{ f: string; style?: React.CSSProperties }> = ({ f, style }) => (
  <Img src={staticFile(`vlad-ultra/ins/${f}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", ...style }} />
);

const Caption: React.FC<{ y: number }> = ({ y }) => (
  <div style={{ position: "absolute", left: 0, right: 0, top: y, display: "flex", justifyContent: "center" }}>
    <div style={{ display: "flex", gap: 14, padding: "12px 26px 14px", borderRadius: 24, background: "rgba(12,12,14,0.82)", fontFamily, fontWeight: 800, fontSize: 54, letterSpacing: -1, color: "#fff", whiteSpace: "nowrap" }}>
      <span>около</span>
      <span style={{ padding: "0 12px 2px", borderRadius: 12, background: LIME, color: INK }}>400</span>
      <span>человек написали</span>
    </div>
  </div>
);

export const PhoneVariants: React.FC<{ variant: number }> = ({ variant }) => {
  const dim = variant === 3 ? 0.4 : variant === 4 ? 0.28 : 0.55;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <OffthreadVideo src={staticFile("vlad-ultra/final-cut.mp4")} startFrom={1100} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} />
      {variant === 1 && (
        <Phone h={1344} x={540} y={940} rot={0}><Vid f="IMG_8177.mp4" from={40} /></Phone>
      )}
      {variant === 2 && (
        <Phone h={1344} x={540} y={940} rot={-7}><Vid f="IMG_8177.mp4" from={40} /></Phone>
      )}
      {variant === 3 && (
        <Phone h={1250} x={650} y={930} rot={8}><Vid f="IMG_0804.mp4" from={30} /></Phone>
      )}
      {variant === 4 && (
        <Phone h={1120} x={560} y={1250} rot={-4}><Vid f="IMG_0804.mp4" from={30} /></Phone>
      )}
      {variant === 5 && (
        <>
          <Phone h={1180} x={690} y={900} rot={10}><Vid f="IMG_6890.mp4" from={60} /></Phone>
          <Phone h={1340} x={440} y={980} rot={-6}>
            {/* фото «листают свайпом»: уходящее и входящее */}
            <Photo f="IMG_8690.jpg" style={{ transform: "translateX(-24%) rotate(-5deg) scale(0.94)", opacity: 0.55 }} />
            <Photo f="IMG_7074.jpg" style={{ transform: "translateX(22%) rotate(3deg)", boxShadow: "0 0 40px rgba(0,0,0,0.6)" }} />
            <div style={{ position: "absolute", left: "58%", top: "62%", width: 84, height: 84, borderRadius: "50%", background: "rgba(255,255,255,0.35)", border: "3px solid rgba(255,255,255,0.8)" }} />
            <div style={{ position: "absolute", left: "30%", top: "63%", width: 190, height: 6, borderRadius: 3, background: "linear-gradient(90deg,transparent,rgba(255,255,255,0.8))" }} />
          </Phone>
        </>
      )}
      <Caption y={variant === 4 ? 560 : variant === 3 ? 1640 : 1690} />
    </AbsoluteFill>
  );
};
