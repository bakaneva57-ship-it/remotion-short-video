import React from "react";
import { OffthreadVideo, staticFile, useVideoConfig } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

// Запись экрана телефона в рамке-макете, рядом подпись.
export const ScreenCard: React.FC<{
  readonly video: string;
  readonly startFromSec: number;
  readonly chip: string;
  readonly label: string;
  readonly caption: string;
}> = ({ video, startFromSec, chip, label, caption }) => {
  const { fps } = useVideoConfig();
  const phone = useAppear(2);
  const text = useAppear(10);

  return (
    <CardShell>
      <div style={{ display: "flex", alignItems: "center", gap: 44 }}>
        <div
          style={{
            width: 270,
            height: 586,
            flexShrink: 0,
            padding: 12,
            borderRadius: 56,
            backgroundColor: COLORS.text,
            transform: `scale(${0.9 + 0.1 * phone})`,
            opacity: phone,
          }}
        >
          <div
            style={{
              width: "100%",
              height: "100%",
              borderRadius: 44,
              overflow: "hidden",
              backgroundColor: COLORS.background,
            }}
          >
            <OffthreadVideo
              src={staticFile(video)}
              startFrom={Math.round(startFromSec * fps)}
              muted
              style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "top" }}
            />
          </div>
        </div>
        <div style={{ opacity: text, transform: `translateX(${(1 - text) * 40}px)` }}>
          <div
            style={{
              display: "inline-block",
              padding: "10px 28px",
              borderRadius: 999,
              fontSize: 40,
              color: COLORS.onAccent,
              backgroundColor: COLORS.accent,
            }}
          >
            {chip}
          </div>
          <div style={{ fontSize: 84, lineHeight: 1.02, marginTop: 24, letterSpacing: "-0.01em" }}>
            {label}
          </div>
          <div style={{ fontSize: 44, color: COLORS.muted, marginTop: 14 }}>
            {caption}
          </div>
        </div>
      </div>
    </CardShell>
  );
};
