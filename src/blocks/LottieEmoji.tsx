import { Lottie, LottieAnimationData } from "@remotion/lottie";
import React, { useEffect, useState } from "react";
import { cancelRender, staticFile, useDelayRender } from "remotion";

const cache: Record<string, LottieAnimationData> = {};

// Анимированный эмодзи (Google Noto Animated Emoji) из public/assets/lottie/<name>.json
export const LottieEmoji: React.FC<{
  readonly name: string;
  readonly size: number;
}> = ({ name, size }) => {
  const { delayRender, continueRender } = useDelayRender();
  const [handle] = useState(() => delayRender(`lottie ${name}`));
  const [data, setData] = useState<LottieAnimationData | null>(cache[name] ?? null);

  useEffect(() => {
    if (cache[name]) {
      setData(cache[name]);
      continueRender(handle);
      return;
    }

    fetch(staticFile(`assets/lottie/${name}.json`))
      .then((res) => res.json())
      .then((json: LottieAnimationData) => {
        cache[name] = json;
        setData(json);
        continueRender(handle);
      })
      .catch((e) => cancelRender(e));
  }, [name, handle, continueRender]);

  if (!data) {
    return null;
  }

  return <Lottie animationData={data} loop style={{ width: size, height: size }} />;
};
