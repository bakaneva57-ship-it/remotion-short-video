import React from "react";
import { AbsoluteFill } from "remotion";
import { FRAME } from "../tokens/layout";

// Границы интерфейса Instagram (Reels). Источники расходятся: сверху 110-270 px,
// снизу 320-670 px, справа 120 px. Берём компромисс: сверху 250, снизу 420, справа 120, слева 60.
export const IG_SAFE = { top: 250, bottom: 420, left: 60, right: 120 } as const;

const zone: React.CSSProperties = {
  position: "absolute",
  backgroundColor: "rgba(255, 60, 60, 0.28)",
  color: "#fff",
  fontFamily: "sans-serif",
  fontSize: 28,
  display: "flex",
  justifyContent: "center",
  alignItems: "center",
};

// Полупрозрачные красные зоны, куда нельзя ставить важное. Включается переключателем safeGuides в Studio.
export const SafeGuides: React.FC = () => (
  <AbsoluteFill style={{ zIndex: 50, pointerEvents: "none" }}>
    <div style={{ ...zone, top: 0, left: 0, right: 0, height: IG_SAFE.top }}>
      Instagram: верх
    </div>
    <div
      style={{
        ...zone,
        bottom: 0,
        left: 0,
        right: 0,
        height: IG_SAFE.bottom,
      }}
    >
      Instagram: подпись и кнопки
    </div>
    <div
      style={{
        ...zone,
        top: IG_SAFE.top,
        bottom: IG_SAFE.bottom,
        right: 0,
        width: IG_SAFE.right,
      }}
    >
      кнопки
    </div>
    <div
      style={{
        ...zone,
        top: IG_SAFE.top,
        bottom: IG_SAFE.bottom,
        left: 0,
        width: IG_SAFE.left,
      }}
    />
    <div
      style={{
        position: "absolute",
        top: FRAME.height - IG_SAFE.bottom,
        left: 0,
        right: 0,
        height: 2,
        backgroundColor: "rgba(255,255,255,0.7)",
      }}
    />
  </AbsoluteFill>
);
