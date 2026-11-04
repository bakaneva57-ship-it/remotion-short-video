// Студия: движки → стили (плёнка кадров из рефов стиля) и проекты.
import { Link } from "react-router-dom";
import { api } from "../api";
import { Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

export default function Studio() {
  const engines = useLoad(api.engines);
  const projects = useLoad(api.projects);
  if (engines.error) return <Problem error={engines.error} />;
  if (!engines.data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <h1>Студия</h1>
        <p>Стили, снятые с референсов, по движкам. Кадры на плёнке — планы рефов стиля из Базы; новый реф добавляется
          командой <code>tools/factory fetch &lt;ссылка&gt; --style …</code> и разбирается <code>analyze ref</code>.</p>
      </header>

      {engines.data.map((eng) => (
        <section className="section" key={eng.id}>
          <h2>{eng.title}</h2>
          {eng.styles.length === 0 ? (
            <div className="empty-state">
              <strong>Стилей пока нет</strong>
              Скачайте референс по ссылке и привяжите его к новому стилю — он появится здесь.
            </div>
          ) : (
            [...eng.styles].sort((a, b) => b.frames.length - a.frames.length || b.refs - a.refs).map((st) => (
              <Link className="style-row" to={`/studio/style/${encodeURIComponent(st.id)}`} key={st.id}>
                <div className="style-meta">
                  <h3>{st.name}</h3>
                  <span className="muted small">{st.author}</span>
                  <div className="facts">
                    <span>рефов {st.refs}</span>
                    <span>паттернов {st.patterns}</span>
                    {st.params.status && <span>{st.params.status}</span>}
                  </div>
                </div>
                <Strip frames={st.frames} emptyText="кадров нет" />
              </Link>
            ))
          )}
        </section>
      ))}

      <section className="section">
        <h2>Проекты</h2>
        {projects.data && (
          <ul className="list">
            {projects.data.map((p) => (
              <li key={p.id} className="row">
                <Link to={`/studio/project/${encodeURIComponent(p.id)}`}>{p.name}</Link>
                <span className="muted small">роликов {p.videos}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </>
  );
}
