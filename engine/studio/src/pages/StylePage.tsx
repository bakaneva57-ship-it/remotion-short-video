// Стиль: референсы (плёнка всех планов), паттерны, правила стиля.
import { Link, useParams } from "react-router-dom";
import { api } from "../api";
import { Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

const STATUS: Record<string, string> = { proven: "проверен", trial: "проба", untested: "не проверен", rejected: "отклонён" };

export default function StylePage() {
  const { id = "" } = useParams();
  const { data, error } = useLoad(() => api.style(id), [id]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const st = data.style;
  return (
    <>
      <header className="page-head">
        <Link to="/studio" className="small muted">Студия</Link>
        <h1>{st.name}</h1>
        <p>{st.params.gist ? `${st.params.gist}. ` : ""}Автор: {st.author}. Версия стиля {st.version}.</p>
      </header>

      <section className="section">
        <h2>Референсы</h2>
        {data.refs.length === 0 ? (
          <div className="empty-state">
            <strong>Рефов пока нет</strong>
            Скачайте ролик автора: tools/factory fetch &lt;ссылка&gt; --style {st.id}
          </div>
        ) : (
          data.refs.map((r) => (
            <div key={r.id} style={{ marginBottom: 28 }}>
              <div className="row" style={{ marginBottom: 8 }}>
                <h3>{r.author}</h3>
                <span className="muted small">{r.platform}</span>
                {r.url && <a className="small" href={r.url} target="_blank" rel="noreferrer">открыть оригинал</a>}
              </div>
              <Strip frames={r.frames} big count={24} emptyText="ещё не разобран: analyze ref" />
            </div>
          ))
        )}
      </section>

      <section className="section grid-2">
        <div>
          <h2 style={{ marginBottom: 16 }}>Паттерны стиля</h2>
          {data.patterns.length === 0 ? (
            <p className="muted">Паттерны появятся после разбора рефов и ваших правок.</p>
          ) : (
            <ul className="list">
              {data.patterns.map((p) => (
                <li key={p.id}><strong>{p.name}</strong><span className="small muted">{STATUS[p.status] ?? p.status}</span></li>
              ))}
            </ul>
          )}
        </div>
        <div>
          <h2 style={{ marginBottom: 16 }}>Правила стиля</h2>
          {data.rules.length === 0 ? (
            <p className="muted">Своих правил у стиля пока нет: действуют общие правила завода.</p>
          ) : (
            <ul className="list">
              {data.rules.map((r) => <li key={r.id}>{r.text}</li>)}
            </ul>
          )}
        </div>
      </section>
    </>
  );
}
