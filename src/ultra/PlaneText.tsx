import React from "react";
import { useCurrentFrame } from "remotion";

export type PlaneTrack = { w: number; h: number; fps: number; start: number; H: number[][] };

type M = number[];
const mul = (a: M, b: M): M => {
  const r: M = [];
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) r.push(a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]);
  return r;
};
const inv = (m: M): M => {
  const [a, b, c, d, e, f, g, h, i] = m;
  const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
  const det = a * A + b * B + c * C;
  return [A, -(b * i - c * h), b * f - c * e, B, a * i - c * g, -(a * f - c * d), C, -(a * h - b * g), a * e - b * d].map((v) => v / det);
};

// Закрепляет детей на плоскости сцены (стена, земля): координаты детей задаются в опорном кадре,
// а матрица H (из scripts/track_plane.py) двигает их вместе с камерой.
// refFrame: слова задаются в координатах того, что видно на этом кадре (по умолчанию на первом).
export const PlaneText: React.FC<{ track: PlaneTrack; refFrame?: number; children: React.ReactNode }> = ({
  track,
  refFrame = 0,
  children,
}) => {
  const frame = useCurrentFrame();
  const at = (f: number) => track.H[Math.min(f, track.H.length - 1)];
  const hn = mul(at(frame), inv(at(refFrame)));
  const h = hn.map((v) => v / hn[8]);
  // CSS matrix3d хранит матрицу по столбцам
  const m = [h[0], h[3], 0, h[6], h[1], h[4], 0, h[7], 0, 0, 1, 0, h[2], h[5], 0, h[8]];
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: track.w,
        height: track.h,
        transformOrigin: "0 0",
        transform: `matrix3d(${m.join(",")})`,
      }}
    >
      {children}
    </div>
  );
};
