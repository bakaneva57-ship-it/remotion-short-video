// Выбор цвета карточки (её решение 17.11, t-ui-colors-all). Цвета лежат в knowledge/colors.json по ключу «вид:id»,
// их читают все страницы через useColors().
import { useCallback, useEffect, useState } from "react";
import { api } from "../api";
import "./kit.css";

export const CARD_PALETTE = ["#fff1e6", "#f4f9e6", "#e3f0ff", "#efeaff", "#ffe8ef", "#e6f7f1", "#fff7c2"];

export function useColors() {
  const [colors, setColors] = useState<Record<string, string>>({});
  useEffect(() => { api.colors().then(setColors, () => {}); }, []);
  const set = useCallback((key: string, color: string) => {
    setColors((c) => { const n = { ...c }; if (color) n[key] = color; else delete n[key]; return n; });
    api.setColor(key, color).catch(() => {});
  }, []);
  return { colors, set };
}

export function ColorPick({ value, onPick }: { value?: string; onPick: (c: string) => void }) {
  const [open, setOpen] = useState(false);
  return (
    <span className="kit-color" onClick={(e) => e.stopPropagation()}>
      <button type="button" className="kit-swatch" style={{ background: value || "#fff" }} aria-label="Цвет карточки" title="Цвет карточки" onClick={() => setOpen(!open)} />
      {open && <span className="kit-pop">
        {CARD_PALETTE.map((c) => <button key={c} type="button" className={`kit-swatch${c === value ? " on" : ""}`} style={{ background: c }} aria-label={c} onClick={() => { onPick(c); setOpen(false); }} />)}
        <button type="button" className="kit-swatch none" aria-label="Без цвета" title="Без цвета" onClick={() => { onPick(""); setOpen(false); }}>×</button>
      </span>}
    </span>
  );
}
