// Стол: ролики в работе (слева), что ждёт вас и что делает завод (справа). Всё в один экран, без служебных id.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, img, type Desk } from "../api";
import { Pencil } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

const day = (t: string | null) => (t ? new Date(t).toLocaleDateString("ru-RU", { day: "numeric", month: "short" }) : "");

function Waiting({ d, reload }: { d: Desk; reload: () => void }) {
  const [sent, setSent] = useState<Record<string, string>>({});
  const analyze = (ref: string) =>
    api.addJob("analyze-ref", [ref]).then(() => { setSent({ ...sent, [ref]: "в очереди" }); reload(); },
      (e: Error) => setSent({ ...sent, [ref]: e.message }));
  const nothing = d.pending_rules.length === 0 && d.unanalyzed.length === 0;
  return (
    <section className="card">
      <h2>{nothing ? "Ждёт вас" : <Pencil>Ждёт вас</Pencil>}</h2>
      {nothing && <p className="muted small">Решать нечего.</p>}
      {d.pending_rules.length > 0 && (
        <p><Link to="/base">Правила на утверждение: {d.pending_rules.length}</Link></p>
      )}
      {d.unanalyzed.map((r) => (
        <div key={r.id} className="line">
          <span>Реф {r.author} ({r.platform}) скачан, но не разобран</span>
          {sent[r.id] ? <span className="small muted">{sent[r.id]}</span>
            : <button className="small-btn" onClick={() => analyze(r.id)}>Разобрать</button>}
        </div>
      ))}
    </section>
  );
}

function Factory({ d }: { d: Desk }) {
  const busy = d.running.length + d.waiting.length;
  return (
    <section className="card">
      <h2>Завод сейчас</h2>
      {busy === 0 ? <p className="muted small">Очередь пуста.</p> : (
        <>
          {d.running.map((r) => <div key={r.time} className="line"><span>Идёт: {r.step}</span><span className="small muted">с {r.time.slice(11, 16)}</span></div>)}
          {d.waiting.length > 0 && <p className="small">Ждут очереди: {d.waiting.map((w) => w.step).join(", ")}</p>}
        </>
      )}
      {d.failed.length > 0 && (
        <details className="small">
          <summary className="status-fail">Не получилось задач: {d.failed.length}</summary>
          {d.failed.map((f) => (
            <div key={f.id} className="fail">
              <b>{f.step}</b> <span className="muted">{day(f.time)} {f.time.slice(11, 16)}</span>
              <pre>{f.error.split("\n").slice(-2).join("\n")}</pre>
            </div>
          ))}
        </details>
      )}
      <p className="small muted base-line">
        В Базе: {d.base.styles} стилей, {d.base.patterns} паттернов, {d.base.rules} правил, {d.base.feedback} ваших правок,
        {" "}{d.base.refs} рефов. <Link to="/base">Искать</Link>
      </p>
    </section>
  );
}

export default function Home() {
  const { data, error, reload } = useLoad(api.desk);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head"><h1>Стол</h1></header>
      <div className="desk">
        <section className="card">
          <div className="card-head"><h2>Ролики в работе</h2><Link to="/videos" className="small">Все ролики</Link></div>
          <ul className="list">
            {data.videos.map((v) => (
              <li key={v.id} className="video-line">
                <div className="video-title">
                  {v.cover && <img className="thumb" src={img(v.cover)} alt="" />}
                  <Link to={`/studio/project/${encodeURIComponent(v.project)}`}><strong>{v.title}</strong></Link>
                  <span className="small muted">{v.last_version ?? "без версии"}{v.feedback ? `, правок ${v.feedback}` : ""}</span>
                </div>
                <span className="small muted clip">{v.project_name}</span>
                {v.last_feedback && <span className="small clip quote">«{v.last_feedback}»</span>}
                <span className="small muted when">{day(v.changed)}</span>
              </li>
            ))}
          </ul>
        </section>
        <div className="desk-side">
          <Waiting d={data} reload={reload} />
          <Factory d={data} />
        </div>
      </div>
    </>
  );
}
