// Ролики: по проектам, плотной таблицей; проекты без роликов в Базе — одной строкой внизу.
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, img } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { VideoMark } from "../ui/VideoMark";

const day = (t: string | null) => (t ? new Date(t).toLocaleDateString("ru-RU", { day: "numeric", month: "short" }) : "—");

const FOLD_KEY = "videos.folded";
const readFolded = (): string[] => { try { return JSON.parse(localStorage.getItem(FOLD_KEY) ?? "[]"); } catch { return []; } };

export default function Videos() {
  const { data, error, reload } = useLoad(api.videos);
  const go = useNavigate();
  const flow = useLoad(api.flow);
  const hide = (id: string, hidden: boolean) => api.videoHide(id, hidden).then(reload, () => undefined);
  const [folded, setFolded] = useState<string[]>(readFolded);
  const toggle = (pid: string) => setFolded((f) => {
    const next = f.includes(pid) ? f.filter((x) => x !== pid) : [...f, pid];
    try { localStorage.setItem(FOLD_KEY, JSON.stringify(next)); } catch { /* без памяти — просто не запомнит */ }
    return next;
  });
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const shortProjects = data.filter((p) => !p.videos.length || p.videos.some((v) => v.format !== "youtube"))
    .map((p) => ({ ...p, videos: p.videos.filter((v) => v.format !== "youtube") }));
  const withVideos = shortProjects.filter((p) => p.videos.length > 0);
  // в списке — ролики с файлом, которые она не убрала; остальное свёрнуто внизу проекта (её слова 11.11)
  const shown = (v: (typeof data)[number]["videos"][number]) => !v.hidden && !!v.file;
  // ревизия 16.11, Г3: порядок «ждёт меня → в работе → готово», слово состояния вместо балла
  type V = (typeof data)[number]["videos"][number];
  const GOOD = ["best", "good", "ok", "normal"];
  const working = (v: V) => !!v.open_notes || (!!v.work && !["done", "failed", "waiting"].includes(v.work.stage));
  const rank = (v: V) => (v.mark === "drop" ? 3 : (v.mark && GOOD.includes(v.mark)) || (!v.mark && v.final) ? 2 : working(v) || (!!v.mark && !GOOD.includes(v.mark)) ? 1 : 0);
  const word = (v: V) => ["ждёт вас", "в работе", "готов", "не берём"][rank(v)];
  const sorted = (vs: V[]) => [...vs].sort((a, b) => rank(a) - rank(b) || (b.changed ?? "").localeCompare(a.changed ?? ""));
  const empty = shortProjects.filter((p) => p.videos.length === 0);
  return (
    <>
      <header className="page-head">
        <h1>Короткие ролики</h1>
        <p>{withVideos.reduce((n, p) => n + p.videos.filter(shown).length, 0)} роликов в {withVideos.length} проектах. Убранные и ролики без файла свёрнуты внизу каждого проекта.</p>
        {flow.data && flow.data.median_h != null && <p className="small" title="Норма из разбора студий: первый принятый вариант за 48 часов и не больше 2 кругов правок">
          <strong>Поток:</strong> принято вами {flow.data.accepted} из {flow.data.total} · от исходника до «нормальный» обычно {Math.round(flow.data.median_h)} ч · в среднем {flow.data.drafts_avg} черновика на ролик · в норме (≤ 48 ч и ≤ 2 кругов) {flow.data.in_norm}</p>}
      </header>
      {withVideos.map((p) => (
        <section className="card section-tight" key={p.id}>
          <div className="card-head">
            <h2><Link to={`/studio/project/${encodeURIComponent(p.id)}`}>{p.name}</Link></h2>
            <span className="row"><span className="small muted">{folded.includes(p.id) ? `роликов ${p.videos.length}` : ""}</span>
              <button onClick={() => toggle(p.id)} aria-expanded={!folded.includes(p.id)}>{folded.includes(p.id) ? "Развернуть" : "Свернуть"}</button></span>
          </div>
          {!folded.includes(p.id) && <table className="grid-table">
            <thead><tr><th>Ролик</th><th>Сейчас</th><th>Оценка</th><th>Версия и судья</th><th>Изменён</th></tr></thead>
            <tbody>
              {sorted(p.videos.filter(shown)).map((v) => (
                <tr key={v.id} className="vid-row" onClick={(e) => { if (!(e.target as HTMLElement).closest("button,a,input")) go(`/video/${encodeURIComponent(v.id)}`); }}>
                  <td className="vid-name"><span className="row">{v.cover && <img className="thumb-row" src={img(v.cover)} alt="" />}<span><strong>{v.title}</strong>
                    {v.about && <span className="small muted clip about-line">«{v.about}…»</span>}</span></span></td>
                  <td className="small"><span className={`vid-state s${rank(v)}`}>{word(v)}</span></td>
                  <td>{v.open_notes ? <span className="tag-redo">на правках: {v.open_notes}</span>
                    : <VideoMark id={v.id} mark={v.mark} file={v.final} title={v.title} compact />}</td>
                  <td className="small clip-cell" title={v.last_version ?? ""}>{(v.last_version ?? "—").split(" — ")[0]}
                    {v.judges?.checker != null && <span className="muted"> · судья {v.judges.checker}{/запрет/.test(v.judges.verdict ?? "") ? ", есть запрет" : ""}</span>}
                    {Number(v.feedback) > 0 && <span className="muted"> · правок {v.feedback}</span>}</td>
                  <td className="small muted">{day(v.changed)} <button className="small-btn" title="Убрать ролик из списков (в Базе он останется)" onClick={() => hide(v.id, true)}>Убрать</button></td>
                </tr>
              ))}
            </tbody>
          </table>}
          {!folded.includes(p.id) && p.videos.some((v) => !shown(v)) && (
            <details className="small hidden-videos">
              <summary>Не берём, стрёмно и убранные: {p.videos.filter((v) => !shown(v)).length} <span className="muted">(ничего не удалено, можно вернуть)</span></summary>
              {p.videos.filter((v) => !shown(v)).map((v) => (
                <div key={v.id} className="line">
                  <span>{v.title} <span className="muted">— {v.hidden ? (v.mark === "drop" ? "не берём" : v.mark === "meh" ? "стрёмно" : "убран") : "файла нет"}</span></span>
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
