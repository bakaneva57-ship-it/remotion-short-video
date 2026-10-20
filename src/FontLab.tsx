import React, { useEffect, useState } from "react";
import { AbsoluteFill, cancelRender, useDelayRender } from "remotion";
import { FONT_KEYS, FONT_WEIGHT, loadSubtitleFont } from "./fonts";

const GREEN = "#39E508";

// Образцы шрифтов для субтитров: одна и та же фраза во всех кандидатах.
export const FontLab: React.FC = () => {
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const [families, setFamilies] = useState<Record<string, string>>({});

  useEffect(() => {
    Promise.all(
      FONT_KEYS.map(async (key) => [key, await loadSubtitleFont(key)] as const),
    )
      .then((entries) => {
        const loaded: Record<string, string> = {};
        for (const entry of entries) {
          loaded[entry[0]] = entry[1];
        }
        setFamilies(loaded);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [continueRender, handle]);

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(160deg, #4b4f5c 0%, #2c2f38 100%)",
        padding: "70px 60px",
        justifyContent: "space-between",
      }}
    >
      {FONT_KEYS.map((key) => (
        <div key={key}>
          <div style={{ fontFamily: "sans-serif", fontSize: 24, color: "#c9ccd6" }}>
            {key}
          </div>
          <div
            style={{
              fontFamily: families[key],
              fontWeight: FONT_WEIGHT[key],
              fontSize: 64,
              whiteSpace: "nowrap",
              lineHeight: 1.1,
              color: "#ffffff",
              textShadow: "0 3px 14px rgba(0,0,0,0.6)",
            }}
          >
            вот такой <span style={{ color: GREEN }}>вайб-кодинг</span>
          </div>
        </div>
      ))}
    </AbsoluteFill>
  );
};
