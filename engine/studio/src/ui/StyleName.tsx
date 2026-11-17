import { VoiceInput } from "./VoiceField";
// Название стиля с карандашом «Переименовать»: новое имя пишется в Базу (style.renamed), старое остаётся псевдонимом.
import { useState, type ReactNode } from "react";
import { api } from "../api";

export function StyleName({ id, name, onRenamed, children }: {
  id: string; name: string; onRenamed: () => void; children: ReactNode;
}) {
  const [draft, setDraft] = useState<string | null>(null);
  const [problem, setProblem] = useState("");
  const [busy, setBusy] = useState(false);
  const save = () => {
    if (draft === null) return;
    if (draft.trim() === name) { setDraft(null); return; }
    setBusy(true);
    api.renameStyle(id, draft).then(() => { setDraft(null); setProblem(""); onRenamed(); },
      (e: Error) => setProblem(e.message)).finally(() => setBusy(false));
  };
  if (draft === null) {
    return (
      <span className="style-name">
        {children}
        <button className="rename-btn" title="Переименовать стиль" aria-label={`Переименовать «${name}»`}
          onClick={() => { setDraft(name); setProblem(""); }}>✎</button>
      </span>
    );
  }
  return (
    <form className="rename-form" onSubmit={(e) => { e.preventDefault(); save(); }}>
      <VoiceInput autoFocus value={draft} maxLength={80} aria-label="Новое название стиля" disabled={busy}
        onValueChange={setDraft} onKeyDown={(e) => e.key === "Escape" && setDraft(null)} />
      <button type="submit" disabled={busy || !draft.trim()}>Сохранить</button>
      <button type="button" className="link-btn" onClick={() => setDraft(null)}>Отмена</button>
      {problem && <span className="small status-fail">{problem}</span>}
    </form>
  );
}
