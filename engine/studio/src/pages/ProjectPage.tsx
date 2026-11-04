// Проект: ролики, ваши правки по каждому (дословно из Базы).
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

export default function ProjectPage() {
  const { id = "" } = useParams();
  const { data, error } = useLoad(() => api.project(id), [id]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <Link to="/studio" className="small muted">Студия</Link>
        <h1>{data.project.name}</h1>
        <p>{data.project.style}</p>
      </header>
      {data.videos.length === 0 ? (
        <div className="empty-state"><strong>Роликов в Базе нет</strong>Ролики проекта появятся, когда их паспорта перенесут в Базу или их соберёт конвейер.</div>
      ) : (
        <ul className="list">
          {data.videos.map((v) => (
            <li key={v.id}>
              <div className="row"><h3>{v.title}</h3>{v.last_version && <span className="small muted">версия {v.last_version}</span>}</div>
              {v.feedback.length > 0 && (
                <ul className="list small">
                  {v.feedback.map((f, i) => (
                    <li key={i}><span className="muted">{f.time.slice(0, 10)}</span> {f.quote}</li>
                  ))}
                </ul>
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
