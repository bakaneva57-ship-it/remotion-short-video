import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export type UgcMotionCue = { s: number; e: number; kind: "message" | "balance" | "urgent"; palette?: { ink: string; paper: string; accent: string }; overlay?: boolean; message?: string };

const originalPalette = { ink: "#19221f", paper: "#f6f0e5", accent: "#d9eeaa" };

export const UgcMotion: React.FC<{ cue: UgcMotionCue; font: string }> = ({ cue, font }) => {
  const {kind, overlay, message, palette = originalPalette} = cue;
  const {ink, paper, accent: lime} = palette;
  const foreground = palette === originalPalette ? paper : ink;
  const background = overlay ? "transparent" : palette === originalPalette ? ink : paper;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const elapsed = frame / fps;
  const enter = spring({ frame, fps, config: { damping: 21 } });
  const sendAt = 1.15;
  const send = spring({ frame: frame - sendAt * fps, fps, config: { damping: 19 } });
  const meet = interpolate(elapsed, [0.35, 1.35], [125, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{ background, color: foreground, fontFamily: font, alignItems: "center", justifyContent: "center" }}>
      <div style={{ width: 830, marginTop: overlay ? -1260 : -200, transform: `translateY(${(1 - enter) * 52}px) scale(${overlay ? .76 : 1})` }}>
        {kind === "message" && (
          <div style={{ background: paper, color: ink, borderRadius: 40, overflow: "hidden",
            boxShadow: "0 30px 90px #080d0a66", fontFamily: "Arial, sans-serif" }}>
            <div style={{ padding: "29px 43px", borderBottom: `2px solid ${lime}` }}>
              <div style={{ fontSize: 23, marginBottom: 10, color: ink }}>Пример переписки</div>
              <div style={{ fontSize: 48, fontWeight: 700 }}>Бывший</div>
            </div>
            <div style={{ padding: "45px 36px", height: 300, display: "flex", alignItems: "center" }}>
              <div style={{ padding: "23px 34px", borderRadius: "35px 35px 35px 8px", background: palette === originalPalette ? "#dce7d8" : lime,
                fontSize: 50, transform: `translateY(${elapsed < sendAt ? 0 : (1 - send) * 22}px)` }}>
                {elapsed < sendAt ? (
                  <div style={{ display: "flex", gap: 12, padding: "10px 0" }}>
                    {[0, 1, 2].map((i) => <div key={i} style={{ width: 12, height: 12, borderRadius: "50%",
                      background: ink, opacity: 0.5 + 0.4 * Math.sin(elapsed * 9 - i),
                      transform: `translateY(${Math.sin(elapsed * 9 - i) * 5}px)` }} />)}
                  </div>
                ) : message ?? "Скучаю. Можем поговорить?"}
              </div>
            </div>
          </div>
        )}
        {kind === "balance" && (
          <div style={{ position: "relative", height: 470, display: "flex", alignItems: "center", justifyContent: "center" }}>
            <div style={{ position: "absolute", left: 60 - meet, width: 370, height: 370, borderRadius: "50%", border: `4px solid ${foreground}`, background: `${foreground}1a` }} />
            <div style={{ position: "absolute", right: 60 - meet, width: 370, height: 370, borderRadius: "50%", border: `4px solid ${lime}`, background: `${lime}32` }} />
            <div style={{ position: "absolute", left: 60 - meet, width: 370, textAlign: "center", fontSize: 52 }}>Рацио</div>
            <div style={{ position: "absolute", right: 60 - meet, width: 370, textAlign: "center", fontSize: 52, color: foreground }}>Эмоции</div>
          </div>
        )}
        {kind === "urgent" && (
          <div style={{ display: "grid", placeItems: "center", gap: 36 }}>
            <div style={{ fontFamily: "Arial, sans-serif", fontSize: 30 }}>Помощник</div>
            <div style={{ borderRadius: 85, padding: "38px 105px", color: ink, background: lime,
              fontSize: 100, scale: elapsed < 0.7 ? 1 : 0.9 + 0.1 * send }}>Срочно</div>
            <div style={{ display: "flex", alignItems: "center", gap: 9, height: 60, opacity: send }}>
              {[17, 32, 49, 25, 41, 55, 25].map((h, i) => <div key={i} style={{ width: 8, height: h * (0.75 + 0.25 * Math.sin(elapsed * 10 - i)),
                background: foreground, borderRadius: 5 }} />)}
            </div>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
