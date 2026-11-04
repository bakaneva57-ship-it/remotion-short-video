// Стили: плотная сетка карточек с плёнкой кадров; стили без кадров — одной строкой; пустые движки — одной строкой.
import { Link } from "react-router-dom";
import { api, type Style } from "../api";
import { Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

const styleLink = (st: Style) => `/studio/style/${encodeURIComponent(st.id)}`;

export default function Studio() {
  const { data, error } = useLoad(api.engines);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const used = data.filter((e) => e.styles.length > 0);
  const unused = data.filter((e) => e.styles.length === 0);
  return (
    <>
      <header className="page-head">
        <h1>Стили</h1>
        <p>Рецепты монтажа, снятые с роликов других авторов. Кадры — планы разобранных рефов. Новый реф: Входящие → «Скачать по ссылке» со стилем.</p>
      </header>
      {used.map((eng) => {
        const withFrames = eng.styles.filter((s) => s.frames.length > 0);
        const without = eng.styles.filter((s) => s.frames.length === 0);
        return (
          <section className="section-tight" key={eng.id}>
            <h2 className="eng-title">{eng.title}</h2>
            <div className="style-grid">
              {withFrames.map((st) => (
                <Link className="card style-card" to={styleLink(st)} key={st.id}>
                  <div className="card-head"><h3>{st.name}</h3><span className="small muted">{st.author}</span></div>
                  <Strip frames={st.frames} count={5} emptyText="" />
                  <div className="facts"><span>рефов {st.refs}</span><span>паттернов {st.patterns}</span>
                    {st.params.status && <span>{st.params.status}</span>}</div>
                </Link>
              ))}
            </div>
            {without.length > 0 && (
              <p className="small muted" style={{ marginTop: 10 }}>
                Ещё без разобранных рефов ({without.length}):{" "}
                {without.map((st, i) => <span key={st.id}>{i > 0 && ", "}<Link to={styleLink(st)}>{st.name}</Link></span>)}
              </p>
            )}
          </section>
        );
      })}
      {unused.length > 0 && (
        <p className="small muted">Движки без стилей: {unused.map((e) => e.title).join(", ")}.</p>
      )}
    </>
  );
}
