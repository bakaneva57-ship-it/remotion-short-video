// Этаж 2 — движок: описание и сетка карточек стилей (с кадрами — первыми); внизу проекты на движке одной строкой.
import { Link, useParams } from "react-router-dom";
import { api, type StyleCard } from "../api";
import { Crumbs, Help, Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

export const styleLink = (id: string) => `/studio/style/${encodeURIComponent(id)}`;

function Card({ st }: { st: StyleCard }) {
  return (
    <article className="card style-card">
      <Strip frames={st.frames} count={3} emptyText="рефы не разобраны" />
      <h3><Link to={styleLink(st.id)} className="stretch">{st.name}</Link></h3>
      <span className="small muted clip">{st.author}</span>
      <div className="facts">
        <span>рефов {st.refs}</span>
        {st.videos > 0 && <span>роликов {st.videos}</span>}
        {st.params.status && <span>{st.params.status}</span>}
      </div>
    </article>
  );
}

export default function EnginePage() {
  const { id = "" } = useParams();
  const { data, error } = useLoad(() => api.engine(id), [id]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const e = data.engine;
  return (
    <>
      <header className="page-head">
        <Crumbs path={[{ to: "/studio", label: "Студия" }, { label: e.name }]} />
        <div className="title-row">
          <h1>{e.name}</h1><Help k="engine.card" />
          <span className={`badge${e.status === "зазор" ? " badge-gap" : ""}`}>{e.status}</span><Help k="engine.status" />
        </div>
        <p className="wide">{e.how} <span className="small muted">Инструменты: {e.tools.join(", ")}</span> <Help k="engine.tools" /></p>
      </header>

      <section className="section-tight">
        <div className="title-row"><h2>Стили</h2><Help k="engine.styles" /><span className="muted small">{data.styles.length}</span></div>
        {data.styles.length === 0 ? (
          <p className="muted small">Стилей пока нет. Стиль появится, когда скачаем рефы автора во «Входящих» и разберём их.</p>
        ) : (
          <div className="style-grid">{data.styles.map((st) => <Card key={st.id} st={st} />)}</div>
        )}
      </section>

      <p className="small muted">
        Проекты на движке <Help k="engine.projects" />:{" "}
        {data.projects.map((p, i) => (
          <span key={p.id}>{i > 0 && ", "}<Link to={`/studio/project/${encodeURIComponent(p.id)}`}>{p.name}</Link>
            {p.videos > 0 && ` (${p.videos})`}</span>
        ))}
      </p>
    </>
  );
}
