import React from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile } from "remotion";

export type VariantProps = { bg: string; font: string; label?: string };

const FONTS: Record<string, string> = {
  druk: "DrukCyr-Heavy.ttf",
  drukSuper: "DrukCyr-Super.ttf",
  pobeda: "pobeda-bold.ttf",
  anticva: "Anticva-Regular.otf",
  lobelia: "Lobelia.ttf",
  evolventa: "Evolventa-Bold.otf",
};

// Фоны для согласования: все без перспективы и частиц
const Bg: React.FC<{ kind: string }> = ({ kind }) => {
  if (kind === "dots") {
    return (
      <AbsoluteFill
        style={{
          background: "radial-gradient(ellipse at 50% 40%, #1b1b22 0%, #0c0c10 80%)",
          backgroundImage:
            "radial-gradient(rgba(255,255,255,.14) 1.6px, transparent 1.7px), radial-gradient(ellipse at 50% 40%, #1b1b22 0%, #0c0c10 80%)",
          backgroundSize: "44px 44px, 100% 100%",
        }}
      />
    );
  }
  if (kind === "blur") {
    return (
      <AbsoluteFill>
        <Img src={staticFile("yt/frame.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "blur(38px) brightness(.45) saturate(1.2)", transform: "scale(1.15)" }} />
      </AbsoluteFill>
    );
  }
  if (kind === "cream") {
    return (
      <AbsoluteFill
        style={{
          background: "#F6EEDF",
          backgroundImage: "linear-gradient(rgba(14,13,12,.07) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(14,13,12,.07) 1.5px, transparent 1.5px)",
          backgroundSize: "230px 250px",
        }}
      />
    );
  }
  if (kind === "teal") {
    return (
      <AbsoluteFill
        style={{
          background: "linear-gradient(160deg, #0f6f73 0%, #0a3d4a 55%, #071d28 100%)",
        }}
      />
    );
  }
  return <AbsoluteFill style={{ background: "#0a0a0a" }} />;
};

export const Variants: React.FC<VariantProps> = ({ bg, font, label }) => {
  const [handle] = React.useState(() => delayRender("font"));
  React.useEffect(() => {
    const f = new FontFace("Display", `url(${staticFile("yt/fonts/" + (FONTS[font] ?? FONTS.druk))})`);
    f.load()
      .then(() => {
        document.fonts.add(f);
        continueRender(handle);
      })
      .catch(() => continueRender(handle));
  }, [font, handle]);
  const light = bg === "cream";
  const ink = light ? "#141210" : "#ffffff";
  const accent = light ? "#E5352B" : "#FF8A1F";
  return (
    <AbsoluteFill>
      <Bg kind={bg} />
      {/* заголовок сцены вместо шаблонной красной кнопки */}
      <div style={{ position: "absolute", left: 110, top: 120, fontFamily: "Display, sans-serif", color: ink, lineHeight: 0.95 }}>
        <div style={{ fontSize: 120, opacity: 0.85, textTransform: "uppercase", position: "relative", display: "inline-block" }}>
          «Одна кнопка»
          <div style={{ position: "absolute", left: -10, right: -10, top: "52%", height: 12, background: accent, transform: "rotate(-2deg)" }} />
        </div>
        <div style={{ fontSize: 250, textTransform: "uppercase", marginTop: 10 }}>
          Кнопки <span style={{ color: accent }}>нет</span>
        </div>
        <div style={{ fontSize: 58, textTransform: "none", marginTop: 18, opacity: 0.9 }}>но вот что есть вместо неё</div>
      </div>
      {/* вставка-скриншот, как у заказчика: вертикальная рамка на фоне */}
      <div
        style={{
          position: "absolute",
          right: 150,
          top: 150,
          width: 640,
          borderRadius: 22,
          overflow: "hidden",
          boxShadow: "0 40px 90px rgba(0,0,0,.45)",
          transform: "rotate(2.5deg)",
          border: light ? "6px solid #141210" : "4px solid rgba(255,255,255,.18)",
        }}
      >
        <Img src={staticFile("yt/ref-davinci.jpg")} style={{ width: "100%", display: "block" }} />
      </div>
      {label && (
        <div style={{ position: "absolute", left: 40, bottom: 28, fontFamily: "Arial", fontSize: 28, color: light ? "#141210" : "#fff", opacity: 0.7 }}>{label}</div>
      )}
    </AbsoluteFill>
  );
};
