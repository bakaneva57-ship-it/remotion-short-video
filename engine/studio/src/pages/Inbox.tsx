// Входящие: скачать ролик по ссылке (трата — только отдельной кнопкой), папки с телефона, что уже пришло.
import { useState, type FormEvent } from "react";
import { Link } from "react-router-dom";
import { api, img, SpendNeeded } from "../api";
import { Pencil } from "../ui/marks";
import { Uploader } from "../ui/Uploader";
import { Problem, useLoad } from "../ui/useLoad";

type Sent = { kind: "queued" | "error"; text: string } | { kind: "spend"; text: string } | null;

function FetchForm({ onQueued }: { onQueued: () => void }) {
  const stylesList = useLoad(api.styles);
  const [url, setUrl] = useState("");
  const [style, setStyle] = useState("");
  const [analyze, setAnalyze] = useState(true);
  const [sent, setSent] = useState<Sent>(null);
  const styles = stylesList.data ?? [];

  const send = (approve: boolean) => {
    setSent(null);
    api.fetchUrl(url, style, analyze, approve).then(
      () => { setSent({ kind: "queued", text: "Поставлено в очередь." }); setUrl(""); onQueued(); },
      (e: Error) => setSent(e instanceof SpendNeeded ? { kind: "spend", text: e.message } : { kind: "error", text: e.message }),
    );
  };
  const submit = (ev: FormEvent) => { ev.preventDefault(); if (url.trim()) send(false); };

  return (
    <form className="fetch-form panel" onSubmit={submit}>
      <label className="field wide">
        <span>Ссылка на ролик</span>
        <input type="text" inputMode="url" value={url} onChange={(e) => setUrl(e.target.value)}
          placeholder="https://www.tiktok.com/@автор/video/…" required />
      </label>
      <label className="field">
        <span>Стиль</span>
        <select value={style} onChange={(e) => setStyle(e.target.value)}>
          <option value="">без стиля</option>
          {styles.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
        </select>
      </label>
      <label className="check">
        <input type="checkbox" checked={analyze} onChange={(e) => setAnalyze(e.target.checked)} />
        сразу разобрать: планы, кадры, речь
      </label>
      <button type="submit">Скачать</button>

      {sent?.kind === "spend" && (
        <div className="spend" role="alert">
          <Pencil>Нужно ваше «да» на трату</Pencil>
          <p>{sent.text} Без подтверждения ничего не скачается и не спишется.</p>
          <div className="row">
            <button type="button" className="pencil" onClick={() => send(true)}>Скачать за $0,005</button>
            <button type="button" onClick={() => setSent(null)}>Отмена</button>
          </div>
        </div>
      )}
      {sent?.kind === "queued" && (
        <p className="status-ok small" role="status">{sent.text} Ход виден в разделе <Link to="/queue">Очередь</Link>.</p>
      )}
      {sent?.kind === "error" && <p className="status-fail small" role="alert">Не поставлено: {sent.text}</p>}
    </form>
  );
}

export default function Inbox() {
  const { data, error, reload } = useLoad(api.inbox);
  const projects = useLoad(api.projects);
  const [project, setProject] = useState<Record<string, string>>({});
  const [done, setDone] = useState<Record<string, string>>({});
  if (error) return <Problem error={error} />;

  const runFootage = (folder: string) => {
    const p = project[folder];
    if (!p) return;
    api.footage(folder, p).then(
      () => setDone({ ...done, [folder]: "разбор поставлен в очередь" }),
      (e: Error) => setDone({ ...done, [folder]: `не поставлено: ${e.message}` }),
    );
  };

  return (
    <>
      <header className="page-head">
        <h1>Загрузить</h1>
        <p>Перетащите файлы с телефона или вставьте ссылку на чужой ролик — дальше завод сам.</p>
      </header>

      <section className="section">
        <h2>Загрузить исходники</h2>
        <Uploader />
      </section>

      <section className="section">
        <h2>Скачать по ссылке</h2>
        <FetchForm onQueued={reload} />
        <p className="muted small" style={{ marginTop: 8 }}>YouTube и TikTok скачиваются бесплатно. Instagram — через Apify,
          около $0,005 за ролик, и только после подтверждения. Уже скачанный ролик повторно не скачивается.</p>
      </section>

      {!data ? <p className="muted">Загружаю…</p> : (
        <details className="section"><summary className="small muted">Что уже скачано и разобрано</summary>
          <section className="section">
            <h2>Скачано по ссылке</h2>
            {data.fetched.length === 0 ? (
              <div className="empty-state"><strong>Пока ничего не скачано</strong>Вставьте ссылку выше — ролик появится здесь.</div>
            ) : (
              <ul className="list">
                {data.fetched.map((r) => (
                  <li key={r.id} className="ref-row">
                    <div className="frame mini">{r.keyframe ? <img src={img(r.keyframe)} alt="" loading="lazy" /> : null}</div>
                    <div>
                      <strong>{r.author}</strong> <span className="muted small">{r.platform}, {r.time.slice(0, 10)}</span>
                      <div className="row small muted">
                        <span>{r.keyframe ? "разобран" : "ещё не разобран"}</span>
                        {r.url && <a href={r.url} target="_blank" rel="noreferrer">открыть оригинал</a>}
                      </div>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </section>

          <section className="section">
            <h2>С телефона</h2>
            <p className="muted small" style={{ marginBottom: 12 }}>Папки из iCloud «Монтаж-обмен / входящие». Клипы, которые
              ещё в облаке, разбор пропустит: их сначала нужно скачать в Finder («Загрузить сейчас»).</p>
            {data.folders.length === 0 ? (
              <div className="empty-state"><strong>Папок нет</strong>Положите клипы с телефона в {data.incoming}.</div>
            ) : (
              <ul className="list">
                {data.folders.map((f) => (
                  <li key={f.name} className="folder-row">
                    <div className="folder-meta">
                      <strong>{f.name}</strong>
                      <span className="small">клипов {f.videos}</span>
                      {f.in_cloud > 0 && <span className="small muted">в облаке {f.in_cloud}</span>}
                      <span className="small muted">{f.changed.slice(0, 10)}</span>
                    </div>
                    <select aria-label={`Проект для папки ${f.name}`} value={project[f.name] ?? ""}
                      onChange={(e) => setProject({ ...project, [f.name]: e.target.value })}>
                      <option value="">проект…</option>
                      {projects.data?.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
                    </select>
                    <button onClick={() => runFootage(f.name)} disabled={!project[f.name]}>Разобрать исходники</button>
                    {done[f.name] && <span className="small status-ok" role="status">{done[f.name]}</span>}
                  </li>
                ))}
              </ul>
            )}
          </section>

          {data.footage.length > 0 && (
            <section className="section">
              <h2>Разборы исходников</h2>
              <ul className="list">
                {data.footage.map((e) => (
                  <li key={e.id} className="row">
                    <span className="muted small">{e.time.slice(0, 10)}</span>
                    <span>{e.subject.replace("project:", "")}</span>
                    <span className="small">клипов {String(e.data.clips)}</span>
                    {Number(e.data.in_cloud) > 0 && <span className="small muted">не разобрано (в облаке) {String(e.data.in_cloud)}</span>}
                    <span className="small muted">{String(e.data.report)}</span>
                  </li>
                ))}
              </ul>
            </section>
          )}
        </details>
      )}
    </>
  );
}
