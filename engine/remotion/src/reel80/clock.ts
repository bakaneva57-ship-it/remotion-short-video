import { createContext, useContext } from "react";
import { useVideoConfig } from "remotion";

// Для вставки: переводит время в исходном видео (секунды) во время от начала самой вставки.
// Так события внутри вставки (клик, смена канала) попадают точно на слова, даже если внутри вырезаны паузы.
export const SceneClockContext = createContext<(originalSec: number) => number>(
  (originalSec) => originalSec,
);

// Возвращает функцию "исходная секунда -> кадр внутри вставки".
export const useFrameAt = (): ((originalSec: number) => number) => {
  const toLocalSec = useContext(SceneClockContext);
  const { fps } = useVideoConfig();
  return (originalSec) => toLocalSec(originalSec) * fps;
};
