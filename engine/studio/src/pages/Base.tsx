// База: поиск по словам и по смыслу, правила (предложенные — на утверждение).
import { useState, type FormEvent } from "react";
import { api, type Hit } from "../api";
import { Pencil } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

export default function Base() {
  const [q, setQ] = useState("");
  const [mode, setMode] = useState<"words" | "meaning">("meaning");
  const [hits, setHits] = useState<Hit[] | null>(null);
  const [busy, setBusy] = useState(false);
  const [searchError, setSearchError] = useState<string | null>(null);
  const [status, setStatus] = useState<"proposed" | "approved" | "rejected">("proposed");
  const rules = useLoad(() => api.rules(status), [status]);

  const run = (e: FormEvent) => {
    e.preventDefault();
    if (!q.trim()) return;
    setBusy(true);
    setSearchError(null);
    api.search(q, mode).then(setHits, (err: Error) => setSearchError(err.message)).finally(() => setBusy(false));
  };

  const decide = async (id: string, decision: "approve" | "reject") => {
    const reason = decision === "reject" ? window.prompt("Почему отклоняете? Это тоже знание: «так не надо».") ?? "" : "";
    if (decision === "reject" && !reason.trim()) return;
    await api.decide(id, decision, reason);
    rules.reload();
  };

  return (
    <>
      <header className="page-head">
        <h1>База</h1>
        <p>Всё, что завод узнал: стили, паттерны, ваши правки, ошибки и правила. Ничего не удаляется — исправления
          дописываются поверх.</p>
      </header>

      <section className="section">
        <form onSubmit={run} className="row" style={{ alignItems: "center", marginBottom: 16 }} role="search">
          <div className="toggle" aria-label="Как искать">
            <button type="button" aria-pressed={mode === "meaning"} onClick={() => setMode("meaning")}>по смыслу</button>
            <button type="button" aria-pressed={mode === "words"} onClick={() => setMode("words")}>по словам</button>
          </div>
          <div style={{ flex: 1, minWidth: 240 }}>
            <input type="search" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Что найти"
              placeholder="например: текст не должен закрывать лицо" />
          </div>
          <button type="submit" disabled={busy}>{busy ? "Ищу…" : "Найти"}</button>
        </form>
        {searchError && <Problem error={searchError} />}
        {hits && (
          hits.length === 0 ? <p className="muted">Ничего не нашлось. Попробуйте поиск по смыслу или другие слова.</p> : (
            <ul className="list panel">
              {hits.map((h, i) => (
                <li key={i}>
                  <span className="small muted">{h.subject}{h.score !== undefined ? `, совпадение ${Math.round(h.score * 100)}%` : ""}</span>
                  <span>{h.label ?? h.snip?.replace(/[[\]]/g, "")}</span>
                </li>
              ))}
            </ul>
          )
        )}
      </section>

      <section className="section">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 16 }}>
          <h2>{status === "proposed" && rules.data?.length ? <Pencil>Правила</Pencil> : "Правила"}</h2>
          <div className="toggle" aria-label="Какие правила показать">
            <button aria-pressed={status === "proposed"} onClick={() => setStatus("proposed")}>ждут решения</button>
            <button aria-pressed={status === "approved"} onClick={() => setStatus("approved")}>утверждены</button>
            <button aria-pressed={status === "rejected"} onClick={() => setStatus("rejected")}>отклонены</button>
          </div>
        </div>
        {rules.error && <Problem error={rules.error} />}
        {rules.data && rules.data.length === 0 && (
          <div className="empty-state">
            <strong>{status === "proposed" ? "Решать нечего" : "Пусто"}</strong>
            {status === "proposed" ? "Ферма предложит правило, когда заметит повторяющуюся правку." : "Правил с таким статусом нет."}
          </div>
        )}
        {rules.data && rules.data.length > 0 && (
          <ul className="list">
            {rules.data.map((r) => (
              <li key={r.id}>
                <div className="row"><span className="small muted">{r.id}, {r.scope}</span></div>
                <span>{r.text}</span>
                {status === "proposed" && (
                  <div className="row">
                    <button onClick={() => decide(r.id, "approve")}>Утвердить</button>
                    <button className="pencil" onClick={() => decide(r.id, "reject")}>Отклонить</button>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}
