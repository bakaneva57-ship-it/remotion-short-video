// Пометки «Лайтбокса»: обводка восковым карандашом, плёнка с кадрами 9:16, подсказка «?», строка пути.
import { useId, useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import { img, type Frame } from "../api";
import { HELP } from "../help";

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

// Подсказка «?»: что это и зачем (тексты в help.ts). Открывается наведением, нажатием или с клавиатуры; Esc — закрыть.
export function Help({ k }: { k: string }) {
  const [open, setOpen] = useState(false);
  const [pinned, setPinned] = useState(false);
  const id = useId();
  const text = HELP[k];
  if (!text) return null;
  const close = () => { setOpen(false); setPinned(false); };
  return (
    <span className="help" onMouseEnter={() => setOpen(true)} onMouseLeave={() => !pinned && setOpen(false)}>
      <button type="button" className="help-btn" aria-label="Что это?" aria-describedby={open ? id : undefined}
        onClick={(e) => { e.preventDefault(); e.stopPropagation(); setPinned(!pinned); setOpen(!pinned); }}
        onFocus={() => setOpen(true)} onBlur={close} onKeyDown={(e) => e.key === "Escape" && close()}>?</button>
      {open && <span role="tooltip" id={id} className="help-tip">{text}</span>}
    </span>
  );
}

// Строка пути: Студия › Motion › как Ната — назад на любой этаж одним нажатием.
export function Crumbs({ path }: { path: { to?: string; label: string }[] }) {
  return (
    <nav aria-label="Где я" className="crumbs small">
      {path.map((p, i) => (
        <span key={p.label}>{i > 0 && <span className="sep" aria-hidden="true">›</span>}
          {p.to ? <Link to={p.to}>{p.label}</Link> : <span aria-current="page">{p.label}</span>}</span>
      ))}
    </nav>
  );
}
