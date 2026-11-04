// Этаж 1 — Студия: карточки движков (движок = технология картинки). Нажатие на карточку — этаж 2, стили движка.
import { Link } from "react-router-dom";
import { api, type EngineCard } from "../api";
import { Help, Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

export const engineLink = (id: string) => `/studio/engine/${encodeURIComponent(id)}`;

function Card({ e }: { e: EngineCard }) {
  const gap = e.status === "зазор";
  return (
    <article className={`card engine-card${gap ? " gap" : ""}`}>
      <Strip frames={e.frames} count={6} emptyText={gap ? "стилей пока нет" : "кадров пока нет"} />
      <div className="card-head">
        <h2><Link to={engineLink(e.id)} className="stretch">{e.name}</Link></h2>
        <Help k="engine.card" />
        <span className={`badge${gap ? " badge-gap" : ""}`}>{e.status}</span>
        <Help k="engine.status" />
      </div>
      <p className="how">{e.how}</p>
      <div className="facts">
        <span className="tools">{e.tools.join(", ")}</span>
        <span>стилей {e.styles}</span>
        <span>роликов {e.videos}</span>
      </div>
    </article>
  );
}

export default function Studio() {
  const { data, error } = useLoad(api.engines);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <div className="title-row"><h1>Студия</h1><Help k="studio.page" /></div>
        <p>Движки, на которых делается картинка ролика. Откройте движок, чтобы увидеть его стили.</p>
      </header>
      <div className="engine-grid">{data.map((e) => <Card key={e.id} e={e} />)}</div>
    </>
  );
}
