import React, { useEffect, useState } from "react";
import { AbsoluteFill, cancelRender, useDelayRender } from "remotion";
import { loadFont as loadOnest } from "@remotion/google-fonts/Onest";
import { loadFont as loadGolosText } from "@remotion/google-fonts/GolosText";
import { loadFont as loadManrope } from "@remotion/google-fonts/Manrope";
import { loadFont as loadInterTight } from "@remotion/google-fonts/InterTight";
import { loadFont as loadGeologica } from "@remotion/google-fonts/Geologica";
import { loadFont as loadWixMadeforDisplay } from "@remotion/google-fonts/WixMadeforDisplay";
import { loadFont as loadCommissioner } from "@remotion/google-fonts/Commissioner";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadRaleway } from "@remotion/google-fonts/Raleway";
import { loadFont as loadJost } from "@remotion/google-fonts/Jost";
import { loadFont as loadRoboto } from "@remotion/google-fonts/Roboto";
import { loadFont as loadMulish } from "@remotion/google-fonts/Mulish";

type Loaded = { fontFamily: string; waitUntilDone: () => Promise<void> };

// Кандидаты для шрифта стиля "$80 Edit": все с кириллицей, лёгкое (500) и жирное (700) начертания.
const CANDIDATES: readonly { name: string; load: () => Loaded }[] = [
  { name: "Onest", load: () => loadOnest("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Golos Text", load: () => loadGolosText("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Manrope", load: () => loadManrope("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Inter Tight", load: () => loadInterTight("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Geologica", load: () => loadGeologica("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Wix Madefor Display", load: () => loadWixMadeforDisplay("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Commissioner", load: () => loadCommissioner("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Montserrat", load: () => loadMontserrat("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Raleway", load: () => loadRaleway("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Jost", load: () => loadJost("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Roboto", load: () => loadRoboto("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
  { name: "Mulish", load: () => loadMulish("normal", { weights: ["500", "700"], subsets: ["cyrillic", "latin"] }) },
];

const CREAM = "#f6ead7";

// Образцы: одна и та же двухуровневая фраза в кремовом цвете со свечением на тёмном фоне.
export const FontLab80: React.FC = () => {
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender());
  const [families, setFamilies] = useState<string[]>([]);

  useEffect(() => {
    const loaded = CANDIDATES.map((candidate) => candidate.load());
    Promise.all(loaded.map((item) => item.waitUntilDone()))
      .then(() => {
        setFamilies(loaded.map((item) => item.fontFamily));
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [continueRender, handle]);

  return (
    <AbsoluteFill
      style={{
        background: "linear-gradient(160deg, #2a1f1c 0%, #0f0b0c 100%)",
        padding: "60px 70px",
        justifyContent: "space-between",
      }}
    >
      {CANDIDATES.map((candidate, i) => (
        <div key={candidate.name} style={{ display: "flex", alignItems: "center", gap: 36 }}>
          <div style={{ width: 210, fontFamily: "sans-serif", fontSize: 24, color: "rgba(246,234,215,0.6)" }}>
            {candidate.name}
          </div>
          <div style={{ fontFamily: families[i], color: CREAM, textShadow: "0 0 20px rgba(255,214,160,0.35)", lineHeight: 1.05 }}>
            <div style={{ fontSize: 36, fontWeight: 500 }}>один играет</div>
            <div style={{ fontSize: 66, fontWeight: 700, letterSpacing: "-0.02em" }}>на барабане, а другой</div>
          </div>
        </div>
      ))}
    </AbsoluteFill>
  );
};
