import React, { createContext, useContext } from "react";
import { AbsoluteFill } from "remotion";
import { CaptionFont } from "../load-font";

export type ThemeName = "dark" | "sticker" | "glass";
export type ShellKind = "hud" | "plain" | "selection";

type Theme = {
  readonly shell: ShellKind;
  // Наклон карточки в градусах: у "Стикера" карточки слегка повёрнуты, как наклейки.
  readonly tilt: number;
  readonly vars: Record<string, string>;
};

export const THEMES: Record<ThemeName, Theme> = {
  // Тёмная тема с зелёным акцентом и угловыми HUD-рамками.
  dark: {
    shell: "hud",
    tilt: 0,
    vars: {
      "--bg": "#0b0d12",
      "--stage": "radial-gradient(120% 90% at 50% 0%, #1a2030 0%, #0b0d12 70%)",
      "--card": "rgba(255, 255, 255, 0.06)",
      "--card-border": "rgba(255, 255, 255, 0.14)",
      "--text": "#ffffff",
      "--muted": "rgba(255, 255, 255, 0.6)",
      "--accent": "#39E508",
      "--accent-soft": "rgba(57, 229, 8, 0.16)",
      "--on-accent": "#0b0d12",
      "--surface": "rgba(255, 255, 255, 0.05)",
      "--danger": "#FF4D4D",
      "--shadow": "0 40px 120px rgba(0, 0, 0, 0.5)",
      "--radius": "48px",
      "--weight": "700",
      "--sub-hl": "#39E508",
      "--sub-stage-text": "#ffffff",
      "--sub-stage-hl": "#39E508",
      "--sub-stage-shadow": "0 3px 16px rgba(0,0,0,0.65), 0 1px 3px rgba(0,0,0,0.85)",
      "--img-border": "4px solid rgba(255, 255, 255, 0.14)",
    },
  },
  // По референсу "стиль": белое, припудренный голубой, тёмно-синий, засечки, наклейки.
  sticker: {
    shell: "plain",
    tilt: -1.5,
    vars: {
      "--bg": "#dfeaf5",
      "--stage": "linear-gradient(160deg, #bdd2e3 0%, #e9f1fa 55%, #ffffff 100%)",
      "--card": "#ffffff",
      "--card-border": "#bcd3f2",
      "--text": "#1c1c7c",
      "--muted": "#6a77ad",
      "--accent": "#3f5ef5",
      "--accent-soft": "rgba(63, 94, 245, 0.14)",
      "--on-accent": "#ffffff",
      "--surface": "#e4efff",
      "--danger": "#d93a4a",
      "--shadow": "10px 12px 0 rgba(63, 94, 245, 0.22), 0 30px 70px rgba(40, 60, 140, 0.2)",
      "--radius": "56px",
      "--weight": "700",
      "--sub-hl": "#39E508",
      "--sub-stage-text": "#1c1c7c",
      "--sub-stage-hl": "#1fa319",
      "--sub-stage-shadow": "0 2px 10px rgba(255,255,255,0.75)",
      "--img-border": "10px solid #3f5ef5",
    },
  },
  // По референсу "стиль 2": светлый, стеклянный, крупный гротеск, рамка выделения как в Figma.
  glass: {
    shell: "selection",
    tilt: 0,
    vars: {
      "--bg": "#f3f0fb",
      "--stage": "radial-gradient(90% 70% at 50% 0%, #f7dcec 0%, #efeafc 45%, #ffffff 100%)",
      "--card": "rgba(255, 255, 255, 0.78)",
      "--card-border": "rgba(255, 255, 255, 0.95)",
      "--text": "#2a2a33",
      "--muted": "#8c8c9c",
      "--accent": "#2f5be7",
      "--accent-soft": "rgba(47, 91, 231, 0.12)",
      "--on-accent": "#ffffff",
      "--surface": "rgba(255, 255, 255, 0.7)",
      "--danger": "#e5484d",
      "--shadow": "0 30px 80px rgba(120, 100, 180, 0.28)",
      "--radius": "64px",
      "--weight": "700",
      "--sub-hl": "#39E508",
      "--sub-stage-text": "#2a2a33",
      "--sub-stage-hl": "#1fa319",
      "--sub-stage-shadow": "0 2px 10px rgba(255,255,255,0.75)",
      "--img-border": "6px solid #ffffff",
    },
  },
};

const ThemeContext = createContext<{ name: ThemeName; theme: Theme }>({
  name: "dark",
  theme: THEMES.dark,
});

export const useTheme = (): Theme => useContext(ThemeContext).theme;

// Оборачивает всё дерево: задаёт CSS-переменные выбранной темы.
export const ThemeProvider: React.FC<{
  readonly name: ThemeName;
  readonly children: React.ReactNode;
}> = ({ name, children }) => {
  const theme = THEMES[name];
  const style = {
    ...theme.vars,
    "--font-body": CaptionFont,
    backgroundColor: theme.vars["--bg"],
  } as React.CSSProperties;

  return (
    <ThemeContext.Provider value={{ name, theme }}>
      <AbsoluteFill style={style}>{children}</AbsoluteFill>
    </ThemeContext.Provider>
  );
};
