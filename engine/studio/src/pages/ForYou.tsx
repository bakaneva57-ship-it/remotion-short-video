// «Мне»: всё, где нужно её решение (решение 11.11, rules/studio-ui.md п. 21, 32, 36). Пусто — от неё ничего не нужно.
// «Посмотрела» гасит пункт (Базу не трогает), «Вернуть» — если нажала по ошибке. Названия роликов человеческие, вопрос целиком.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, type MeTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const GROUPS: [string, string][] = [["watch", "Оценить черновик"], ["answer", "Ответить на вопрос"], ["place", "Куда отнести файл"]];

export default function ForYou() {
  const { data, error, reload } = useLoad(api.me);
  const vids = useLoad(api.videos);
  const [pick, setPick] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState("");
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const act = (key: string, f: () => Promise<unknown>) => { setBusy(key); f().then(() => { reload(); window.dispatchEvent(new Event("me-changed")); }).finally(() => setBusy("")); };
  const row = (t: MeTask) => (
    <li key={t.kind + t.key} className="me-row">
      <div className="me-text">
        <b>{t.video ?? t.title}</b>
        {t.video && <p className={t.kind === "answer" ? "me-q" : "small muted"}>{t.title}</p>}
      </div>
      <div className="me-btns">
        {t.kind === "place" ? (
          <>
            <select value={pick[t.key] ?? ""} onChange={(e) => setPick({ ...pick, [t.key]: e.target.value })} aria-label="Ролик для файла">
              <option value="">— ролик —</option>
              {(vids.data ?? []).map((v: { id: string; title?: string }) => <option key={v.id} value={v.id}>{v.title ?? v.id}</option>)}
            </select>
            <button disabled={!pick[t.key] || busy === t.key} onClick={() => act(t.key, () => api.mePlace(t.path!, pick[t.key]))}>Отнести</button>
          </>
        ) : (
          <>
            <Link className="btn" to={t.link}>Открыть</Link>
            <button disabled={busy === t.key} onClick={() => act(t.key, () => api.meSeen(t.key))}>Посмотрела</button>
          </>
        )}
      </div>
    </li>
  );
  return (
    <>
      <header className="page-head">
        <h1>Мне</h1>
        <p>Всё, где нужно ваше решение. Посмотрели — нажмите «Посмотрела», пункт уйдёт вниз в «Уже решено».</p>
      </header>
      {data.tasks.length === 0 && <p className="me-empty">От вас сейчас ничего не нужно.</p>}
      {GROUPS.map(([k, label]) => {
        const part = data.tasks.filter((t) => t.kind === k);
        return part.length ? (
          <section className="section" key={k}>
            <h2>{label} <span className="muted small">{part.length}</span></h2>
            <ul className="me-list">{part.map(row)}</ul>
          </section>
        ) : null;
      })}
      {data.done.length > 0 && (
        <details className="me-done">
          <summary className="small muted">Уже решено ({data.done.length})</summary>
          <ul className="me-list">
            {data.done.map((d) => (
              <li key={d.key} className="me-row small">
                <span>{d.video} <span className="muted">— {d.what}, {d.time.slice(5, 16).replace("T", " ")}</span></span>
                <button className="me-btns" disabled={busy === d.key} onClick={() => act(d.key, () => api.meUnseen(d.key))}>Вернуть</button>
              </li>
            ))}
          </ul>
        </details>
      )}
    </>
  );
}
