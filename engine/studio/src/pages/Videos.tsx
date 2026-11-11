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
  const { data, error, reload } = useLoad(api.videos);
  const hide = (id: string, hidden: boolean) => api.videoHide(id, hidden).then(reload, () => undefined);
  const [folded, setFolded] = useState<string[]>(readFolded);
  const toggle = (pid: string) => setFolded((f) => {
    const next = f.includes(pid) ? f.filter((x) => x !== pid) : [...f, pid];
    try { localStorage.setItem(FOLD_KEY, JSON.stringify(next)); } catch { /* без памяти — просто не запомнит */ }
    return next;
  });
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const withVideos = data.filter((p) => p.videos.length > 0);
  // в списке — ролики с файлом, которые она не убрала; остальное свёрнуто внизу проекта (её слова 11.11)
  const shown = (v: (typeof data)[number]["videos"][number]) => !v.hidden && !!v.file;
  const ready = data.flatMap((p) => p.videos).filter((v) => shown(v) && (v.mark === "best" || v.mark === "good" || v.mark === "ok"));
  const empty = data.filter((p) => p.videos.length === 0);
  return (
    <>
      <header className="page-head">
        <h1>Ролики</h1>
        <p>{withVideos.reduce((n, p) => n + p.videos.filter(shown).length, 0)} роликов в {withVideos.length} проектах. Убранные и ролики без файла свёрнуты внизу каждого проекта.</p>
      </header>
      {ready.length > 0 && (
        <section className="card section-tight">
          <div className="card-head"><h2>Готово к выкладке</h2><span className="small muted">ролики, которым ты поставила «лучший», «хороший» или «нормальный»</span></div>
          <table className="grid-table"><tbody>
            {ready.map((v) => (
              <tr key={v.id}>
                <td><strong>{v.title}</strong></td><td className="small">{v.last_version ?? ""}</td>
                <td><a className="btn" href={v.file ?? ""} download>Скачать</a></td>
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
              {p.videos.filter(shown).map((v) => (
                <tr key={v.id}>
                  <td><span className="row">{v.cover && <img className="thumb" src={img(v.cover)} alt="" />}<span><strong>{v.title}</strong>
                    {v.about && <span className="small muted clip about-line">«{v.about}…»</span>}</span></span></td>
                  <td><VideoMark id={v.id} mark={v.mark} file={v.file} title={v.title} compact /></td>
                  <td className="small">{v.last_version ?? "—"}</td>
                  <td className="small">{v.feedback || ""}</td>
                  <td className="small muted clip-cell">{v.last_feedback ?? ""}</td>
                  <td className="small muted">{day(v.changed)} <button className="small-btn" title="Убрать ролик из списков (в Базе он останется)" onClick={() => hide(v.id, true)}>Убрать</button></td>
                </tr>
              ))}
            </tbody>
          </table>}
          {!folded.includes(p.id) && p.videos.some((v) => !shown(v)) && (
            <details className="small hidden-videos">
              <summary className="muted">Убранные и без файла: {p.videos.filter((v) => !shown(v)).length}</summary>
              {p.videos.filter((v) => !shown(v)).map((v) => (
                <div key={v.id} className="line">
                  <span>{v.title} <span className="muted">— {v.hidden ? (v.mark === "drop" ? "не берём" : "убран") : "файла нет"}</span></span>
                  {v.hidden ? <button className="small-btn" onClick={() => hide(v.id, false)}>Вернуть</button>
                    : <button className="small-btn" onClick={() => hide(v.id, true)}>Убрать</button>}
                </div>
              ))}
            </details>
          )}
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
