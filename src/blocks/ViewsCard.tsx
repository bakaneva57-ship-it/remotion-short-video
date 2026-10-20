import React from "react";
import { Img, staticFile } from "remotion";
import { COLORS } from "../tokens/layout";
import { CardShell } from "./CardShell";
import { useAppear } from "./useAppear";

// Один скриншот ролика с крупной подписью: сколько просмотров и что это значит.
export const ViewsCard: React.FC<{
  readonly image: string;
  readonly chip: string;
  readonly views: string;
  readonly caption: string;
  readonly tone: "bad" | "good";
}> = ({ image, chip, views, caption, tone }) => {
  const shot = useAppear(2);
  const text = useAppear(10);
  const color = tone === "bad" ? COLORS.danger : COLORS.accent;

  return (
    <CardShell>
      <div style={{ display: "flex", alignItems: "center", gap: 44 }}>
        <div
          style={{
            width: 300,
            height: 540,
            flexShrink: 0,
            borderRadius: 32,
            overflow: "hidden",
            border: `4px solid ${COLORS.cardBorder}`,
            transform: `scale(${0.9 + 0.1 * shot})`,
            opacity: shot,
          }}
        >
          <Img
            src={staticFile(image)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        </div>
        <div style={{ opacity: text, transform: `translateX(${(1 - text) * 40}px)` }}>
          <div
            style={{
              display: "inline-block",
              padding: "10px 28px",
              borderRadius: 999,
              fontSize: 40,
              color,
              border: `3px solid ${color}`,
            }}
          >
            {chip}
          </div>
          <div style={{ fontSize: 120, lineHeight: 1.05, marginTop: 28, letterSpacing: "-0.01em" }}>
            {views}
          </div>
          <div style={{ fontSize: 44, color: COLORS.muted, marginTop: 10 }}>
            {caption}
          </div>
        </div>
      </div>
    </CardShell>
  );
};
