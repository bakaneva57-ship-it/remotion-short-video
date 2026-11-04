// Пометки «Лайтбокса»: обводка восковым карандашом и плёнка с кадрами 9:16.
import type { ReactNode } from "react";
import { img, type Frame } from "../api";

// Рукописная обводка: чуть незамкнутый овал, как монтажёр обводит кадр карандашом.
export function Pencil({ children }: { children: ReactNode }) {
  return (
    <span className="pencil-wrap">
      {children}
      <svg className="pencil-mark" viewBox="0 0 100 40" preserveAspectRatio="none" aria-hidden="true">
        <path d="M8 22 C 6 8, 40 3, 62 5 C 86 7, 97 14, 94 24 C 91 35, 55 38, 30 35 C 12 33, 4 27, 12 16" />
      </svg>
    </span>
  );
}

export function Strip({ frames, big, emptyText, count = 6 }: { frames: Frame[]; big?: boolean; emptyText: string; count?: number }) {
  const shown = frames.slice(0, count);
  return (
    <div className={`strip${big ? " big" : ""}`}>
      {shown.length === 0 ? (
        <div className="frame empty">{emptyText}</div>
      ) : (
        shown.map((f) => (
          <figure className="cell" key={`${f.ref}#${f.n}`}>
            <div className="frame">
              <img src={img(f.keyframe)} alt={`План ${f.n}, ${f.t_from.toFixed(1)}–${f.t_to.toFixed(1)} с`} loading="lazy" />
            </div>
            <figcaption className="no">{String(f.n).padStart(3, "0")}</figcaption>
          </figure>
        ))
      )}
    </div>
  );
}
