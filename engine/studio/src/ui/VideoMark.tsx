// Её оценка ролика цветом + «Скачать» (решение 11.11): лучший / хороший / нормальный / перемонтировать / не берём → База; Claude читает `tools/factory video marks`.
import { useState } from "react";
import { api, type VideoMarkId } from "../api";

export const VIDEO_MARKS: [VideoMarkId, string][] = [
  ["best", "Лучший"], ["good", "Хороший"], ["ok", "Нормальный"], ["redo", "Перемонтировать"], ["meh", "Стрёмно"], ["drop", "Не берём"],
];

export function VideoMark({ id, mark, file, title, compact = false }: {
  id: string; mark?: VideoMarkId | null; file?: string | null; title?: string; compact?: boolean;
}) {
  const [cur, setCur] = useState<VideoMarkId | null>(mark ?? null);
  const [err, setErr] = useState("");
  const pick = (m: VideoMarkId) => {
    const was = cur;
    setCur(m); setErr("");
    api.videoMark(id, m).catch((e: Error) => { setCur(was); setErr(e.message); });
  };
  return (
    <span className={`vmarks${compact ? " compact" : ""}`} role="group" aria-label={`Оценка ролика ${title ?? ""}`}>
      {VIDEO_MARKS.map(([m, label]) => (
        <button key={m} type="button" className={`vm vm-${m}`} aria-pressed={cur === m} title={label} onClick={() => pick(m)}>
          {compact ? <span className="vm-dot" aria-hidden="true" /> : label}
          {compact && <span className="sr-only">{label}</span>}
        </button>
      ))}
      {compact && <span className="small vm-word">{VIDEO_MARKS.find(([m]) => m === cur)?.[1] ?? "без оценки"}</span>}
      {file ? <a className="btn vm-dl" href={file} download title="Скачать чистовик">{compact ? "⬇ чистовик" : "⬇ Скачать чистовик"}</a> : <span className="small muted">{compact ? "—" : cur === "best" || cur === "good" || cur === "ok" ? "чистовик собирается сам (~15 мин)" : "чистовик соберётся сам после «Нормальный» и выше"}</span>}
      {err && <span className="small status-bad">{err}</span>}
    </span>
  );
}
