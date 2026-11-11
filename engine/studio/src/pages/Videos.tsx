// Ролики: по проектам, плотной таблицей; проекты без роликов в Базе — одной строкой внизу.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, img } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { VideoMark } from "../ui/VideoMark";

const day = (t: string | null) => (t ? new Date(t).toLocaleDateString("ru-RU", { day: "numeric", month: "short" }) : "—");

const FOLD_KEY = "videos.folded";
const readFolded = (): string[] => { try { return JSON.parse(localStorage.getItem(FOLD_KEY) ?? "[]"); } catch { return []; } };

export default function Videos() {
  const { data, error } = useLoad(api.videos);
  const [folded, setFolded] = useState<string[]>(readFolded);
  const toggle = (pid: string) => setFolded((f) => {
    const next = f.includes(pid) ? f.filter((x) => x !== pid) : [...f, pid];
    try { localStorage.setItem(FOLD_KEY, JSON.stringify(next)); } catch { /* без памяти — просто не запомнит */ }
    return next;
  });
  const ready = useLoad(api.ready);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const withVideos = data.filter((p) => p.videos.length > 0);
  const empty = data.filter((p) => p.videos.length === 0);
  return (
    <>
      <header className="page-head">
        <h1>Ролики</h1>
        <p>{withVideos.reduce((n, p) => n + p.videos.length, 0)} роликов в {withVideos.length} проектах. Ролик открывается в своём проекте.</p>
      </header>
      {ready.data && ready.data.length > 0 && (
        <section className="card section-tight">
          <div className="card-head"><h2>Готово к выкладке</h2><span className="small muted">одобрены тобой; файл как есть, без пережатия</span></div>
          <table className="grid-table"><tbody>
            {ready.data.map((r) => (
              <tr key={r.id}>
                <td><strong>{r.title}</strong></td><td className="small">{r.version}</td>
                <td className="small muted">{r.size_mb} МБ{r.size_mb < 12 ? " — похоже на черновик-превью" : ""}</td>
                <td><a className="btn" href={r.url} download>Скачать</a></td>
              </tr>
            ))}
          </tbody></table>
        </section>
      )}
      {withVideos.map((p) => (
        <section className="card section-tight" key={p.id}>
          <div className="card-head">
            <h2><Link to={`/studio/project/${encodeURIComponent(p.id)}`}>{p.name}</Link></h2>
            <span className="row"><span className="small muted">{p.style}{folded.includes(p.id) ? `, роликов ${p.videos.length}` : ""}</span>
              <button onClick={() => toggle(p.id)} aria-expanded={!folded.includes(p.id)}>{folded.includes(p.id) ? "Развернуть" : "Свернуть"}</button></span>
          </div>
          {!folded.includes(p.id) && <table className="grid-table">
            <thead><tr><th>Ролик</th><th>Оценка</th><th>Версия</th><th>Правок</th><th>Последняя правка</th><th>Изменён</th></tr></thead>
            <tbody>
              {p.videos.map((v) => (
                <tr key={v.id}>
                  <td><span className="row">{v.cover && <img className="thumb" src={img(v.cover)} alt="" />}<span><strong>{v.title}</strong>
                    {v.about && <span className="small muted clip about-line">«{v.about}…»</span>}</span></span></td>
                  <td><VideoMark id={v.id} mark={v.mark} file={v.file} title={v.title} compact /></td>
                  <td className="small">{v.last_version ?? "—"}</td>
                  <td className="small">{v.feedback || ""}</td>
                  <td className="small muted clip-cell">{v.last_feedback ?? ""}</td>
                  <td className="small muted">{day(v.changed)}</td>
                </tr>
              ))}
            </tbody>
          </table>}
        </section>
      ))}
      {empty.length > 0 && (
        <p className="small muted">
          Проекты без роликов в Базе ({empty.length}):{" "}
          {empty.map((p, i) => (
            <span key={p.id}>{i > 0 && ", "}<Link to={`/studio/project/${encodeURIComponent(p.id)}`}>{p.name}</Link></span>
          ))}. Их ролики появятся, когда паспорта перенесут в Базу или ролик соберёт конвейер.
        </p>
      )}
    </>
  );
}
