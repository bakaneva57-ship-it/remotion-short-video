// Этаж 3 — стиль: шапка и вкладки (Обзор, Рефы, Паттерны, Правила, Ролики) — всё на одном экране, без длинной ленты.
import { Link, useParams, useSearchParams } from "react-router-dom";
import { api, type StyleFull } from "../api";
import { Crumbs, Help, Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";
import { engineLink } from "./Studio";

const STATUS: Record<string, string> = { proven: "проверен", trial: "проба", untested: "не проверен", rejected: "отклонён" };
const CAMERA: Record<string, string> = {
  static: "статично", short: "короткий план", zoom_in: "наезд", zoom_out: "отъезд", pan_up: "панорама вверх",
  pan_down: "панорама вниз", pan_left: "панорама влево", pan_right: "панорама вправо", unknown: "не определено",
};
const TABS = [
  { id: "overview", label: "Обзор" }, { id: "refs", label: "Рефы" }, { id: "patterns", label: "Паттерны" },
  { id: "rules", label: "Правила" }, { id: "videos", label: "Ролики" },
] as const;
type Tab = (typeof TABS)[number]["id"];

function Overview({ d }: { d: StyleFull }) {
  const n = d.numbers;
  const total = Object.values(n.camera).reduce((a, b) => a + b, 0);
  const frames = d.refs.flatMap((r) => r.frames).slice(0, 8);
  return (
    <div className="style-overview">
      <section className="card">
        {d.recipe.length === 0 ? <p className="muted small">Подробного рецепта пока нет: стиль описан одной строкой выше.</p> : (
          <dl className="recipe">
            {d.recipe.map((r) => <div key={r.label}><dt>{r.label}</dt><dd>{r.text}</dd></div>)}
          </dl>
        )}
      </section>
      <aside className="style-side">
        <section className="card">
          <div className="title-row"><h3>Кадры</h3><Help k="style.frames" /></div>
          <Strip frames={frames} count={8} emptyText="рефы не разобраны" />
        </section>
        <section className="card">
          <div className="title-row"><h3>Цифры разбора</h3><Help k="style.numbers" /></div>
          {n.refs_analyzed === 0 ? <p className="muted small">Ни один реф ещё не разобран.</p> : (
            <>
              <p className="small">Разобрано рефов: {n.refs_analyzed}. Склеек: {n.shots}. Средний план: {n.avg_shot} с.</p>
              <ul className="bars">
                {Object.entries(n.camera).map(([k, v]) => (
                  <li key={k}><span className="small">{CAMERA[k] ?? k}</span>
                    <span className="bar"><span style={{ width: `${(100 * v) / total}%` }} /></span><span className="small muted">{v}</span></li>
                ))}
              </ul>
            </>
          )}
        </section>
      </aside>
    </div>
  );
}

function Refs({ d }: { d: StyleFull }) {
  if (d.refs.length === 0) return <p className="muted small">Рефов пока нет: скачайте ролики автора во «Входящих» с этим стилем.</p>;
  return (
    <div className="refs-list">
      {d.refs.map((r) => (
        <section key={r.id} className="card">
          <div className="card-head">
            <h3>{r.author}</h3>
            <span className="small muted">{r.platform}, склеек {r.shots}</span>
            {r.url && <a className="small" href={r.url} target="_blank" rel="noreferrer">открыть оригинал</a>}
          </div>
          <Strip frames={r.frames} count={40} emptyText="ещё не разобран" />
        </section>
      ))}
    </div>
  );
}

function Lines({ items, empty }: { items: { key: string; main: string; note?: string }[]; empty: string }) {
  if (items.length === 0) return <p className="muted small">{empty}</p>;
  return <ul className="list card">{items.map((i) => <li key={i.key} className="row"><span>{i.main}</span>{i.note && <span className="small muted">{i.note}</span>}</li>)}</ul>;
}

export default function StylePage() {
  const { id = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const { data, error } = useLoad(() => api.style(id), [id]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const st = data.style;
  const tab = (params.get("tab") as Tab) ?? "overview";
  const count: Record<Tab, number | null> = {
    overview: null, refs: data.refs.length, patterns: data.patterns.length, rules: data.rules.length, videos: data.videos.length,
  };
  return (
    <>
      <header className="page-head">
        <Crumbs path={[{ to: "/studio", label: "Студия" },
          ...(data.engine ? [{ to: engineLink(data.engine.id), label: data.engine.name }] : []), { label: st.name }]} />
        <div className="title-row">
          <h1>{st.name}</h1><Help k="style.page" />
          {st.params.status && <><span className="badge">{st.params.status}</span><Help k="style.status" /></>}
          <span className="muted small">{st.author}</span>
        </div>
        {st.params.gist && <p>{st.params.gist}</p>}
      </header>

      <div className="tabs" role="tablist" aria-label="Разделы стиля">
        {TABS.map((t) => (
          <span key={t.id} className="tab-wrap">
            <button role="tab" aria-selected={tab === t.id} onClick={() => setParams({ tab: t.id }, { replace: true })}>
              {t.label}{count[t.id] !== null && <span className="muted"> {count[t.id]}</span>}
            </button>
            <Help k={`tab.${t.id}`} />
          </span>
        ))}
      </div>

      <div role="tabpanel">
        {tab === "overview" && <Overview d={data} />}
        {tab === "refs" && <Refs d={data} />}
        {tab === "patterns" && <Lines empty="Паттернов пока нет: они появятся из разбора рефов и ваших правок."
          items={data.patterns.map((p) => ({ key: p.id, main: p.name, note: STATUS[p.status] ?? p.status }))} />}
        {tab === "rules" && <Lines empty="Своих правил у стиля пока нет: действуют общие правила завода."
          items={data.rules.map((r) => ({ key: r.id, main: r.text }))} />}
        {tab === "videos" && (data.videos.length === 0 ? <p className="muted small">В этом стиле роликов ещё не делали.</p> : (
          <table className="grid-table card">
            <thead><tr><th>Ролик</th><th>Версия</th><th>Правок</th><th>Проект</th></tr></thead>
            <tbody>{data.videos.map((v) => (
              <tr key={v.id}><td><strong>{v.title}</strong></td><td className="small">{v.last_version ?? "—"}</td>
                <td className="small">{v.feedback || ""}</td>
                <td className="small muted"><Link to={`/studio/project/${encodeURIComponent(v.project)}`}>{v.project_name}</Link></td></tr>
            ))}</tbody>
          </table>
        ))}
      </div>
    </>
  );
}
