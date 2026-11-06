// Выбор шрифта ролика: образцы на фразе ролика по его кадру (кириллица), наши шрифты и кандидаты Google Fonts. Выбор → Базу.
import { useEffect, useState } from "react";
import { api, img, type FontPick } from "../api";
import { Help } from "./marks";

let googleLoaded = false;
const loadGoogle = (names: string[]) => {
  if (googleLoaded || names.length === 0) return;
  googleLoaded = true;
  const link = document.createElement("link");
  link.rel = "stylesheet";
  link.href = `https://fonts.googleapis.com/css2?${names.map((n) => `family=${n.replace(/ /g, "+")}:wght@800`).join("&")}&display=swap&subset=cyrillic`;
  document.head.appendChild(link);
};

export function FontPicker({ videoId, current, phrase, cover, onPicked }: { videoId: string; current: string | null | undefined; phrase: string; cover?: string | null; onPicked?: () => void }) {
  const [open, setOpen] = useState(false);
  const [fonts, setFonts] = useState<FontPick[] | null>(null);
  const [chosen, setChosen] = useState(current ?? null);
  const [note, setNote] = useState("");
  const [err, setErr] = useState("");
  useEffect(() => {
    if (!open || fonts) return;
    api.fonts().then((f) => {
      setFonts(f);
      loadGoogle(f.filter((x) => x.source === "Google").map((x) => x.family));
    }, (e: Error) => setErr(e.message));
  }, [open, fonts]);
  const pick = (f: FontPick) => api.chooseFont(videoId, f.name, f.source).then((r) => { setChosen(f.name); setOpen(false); setNote(r.message ?? ""); onPicked?.(); }, (e: Error) => setErr(e.message));
  return (
    <div className="font-pick">
      <div className="title-row small">
        <span>Шрифт: <strong>{chosen ?? "не выбран"}</strong></span>
        <button className="small-btn" onClick={() => setOpen(!open)}>{open ? "Закрыть" : "Выбрать шрифт"}</button>
        <Help k="video.font" />
      </div>
      {open && (
        <div className="font-grid">
          {fonts?.filter((f) => f.url).map((f) => (
            <style key={f.family}>{`@font-face { font-family: "${f.family}"; src: url("${f.url}"); }`}</style>
          ))}
          {(fonts ?? []).map((f) => (
            <button key={f.name} className={`font-tile${chosen === f.name ? " on" : ""}`} onClick={() => pick(f)} title={`Выбрать ${f.name}`}
              style={{ backgroundImage: cover ? `linear-gradient(rgba(0,0,0,.25),rgba(0,0,0,.25)), url(${img(cover)})` : undefined }}>
              <span className="font-sample" style={{ fontFamily: `"${f.family}"`, fontWeight: 800 }}>{phrase}</span>
              <span className="font-name">{f.name} · {f.source}</span>
            </button>
          ))}
          {!fonts && !err && <span className="small muted">Загружаю шрифты…</span>}
        </div>
      )}
      {err && <span className="small status-fail">{err}</span>}
      {note && <span className="small muted">{note}</span>}
    </div>
  );
}
