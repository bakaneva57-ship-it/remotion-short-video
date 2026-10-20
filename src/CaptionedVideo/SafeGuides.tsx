import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";

// Официальная рамка Instagram Reels (Meta Ads Guide): розовое нельзя занимать важным,
// белое поле (x 65-1015, y 269-1248) безопасно. Файл public/assets/ig-safe-zone.png.
// Включается переключателем safeGuides в Studio, в готовый ролик не попадает.
export const SafeGuides: React.FC = () => (
  <AbsoluteFill style={{ zIndex: 50, pointerEvents: "none" }}>
    <Img
      src={staticFile("assets/ig-safe-zone.png")}
      style={{ width: "100%", height: "100%", opacity: 0.55 }}
    />
  </AbsoluteFill>
);
