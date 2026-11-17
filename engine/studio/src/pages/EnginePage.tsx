import { VoiceInput } from "../ui/VoiceField";
// Этаж 2 — движок: описание и сетка карточек стилей (с кадрами — первыми); внизу проекты на движке одной строкой.
import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { api, SpendNeeded, type StyleCard } from "../api";
import { Crumbs, Help, Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";
import { StyleName } from "../ui/StyleName";

export const styleLink = (id: string) => `/studio/style/${encodeURIComponent(id)}`;

function Card({ st, reload }: { st: StyleCard; reload: () => void }) {
  return (
    <article className="card style-card">
      <Strip frames={st.frames} count={3} emptyText="рефы не разобраны" />
      <StyleName id={st.id} name={st.name} onRenamed={reload}><h3><Link to={styleLink(st.id)} className="stretch">{st.name}</Link></h3></StyleName>
      <span className="small muted clip">{st.author}</span>
      <div className="facts">
        <span>рефов {st.refs}</span>
        {st.videos > 0 && <span>роликов {st.videos}</span>}
        {st.params.status && <span>{st.params.status}</span>}
      </div>
    </article>
  );
}

const FORMATS = ["разговорный динамичный", "перечисление / список", "объяснялка", "другое"];

// «Добавить стиль»: название + формат (+ ссылки на рефы). Ссылки качаются и разбираются очередью; файлы — «Входящие».
function AddStyle({ engine }: { engine: string }) {
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const [name, setName] = useState("");
  const [format, setFormat] = useState(FORMATS[0]);
  const [urls, setUrls] = useState("");
  const [msg, setMsg] = useState("");
  const [spend, setSpend] = useState("");
  const go = async (ok = false) => {
    setMsg("");
    try {
      const r = await api.createStyle(name, format, urls.split(/\s+/).filter(Boolean), engine, ok);
      nav(styleLink(r.id));
    } catch (e) {
      if (e instanceof SpendNeeded) setSpend(e.message); else setMsg((e as Error).message);
    }
  };
  if (!open) return <button className="btn" onClick={() => setOpen(true)}>+ Добавить стиль</button>;
  return (
    <div className="card" style={{ display: "grid", gap: 8, maxWidth: 520 }}>
      <VoiceInput placeholder="Название стиля" value={name} onValueChange={setName} />
      <select value={format} onChange={(e) => setFormat(e.target.value)}>{FORMATS.map((f) => <option key={f}>{f}</option>)}</select>
      <textarea rows={3} placeholder="Ссылки на рефы — по одной в строке (необязательно). Файлы: «Входящие» или iCloud" value={urls} onChange={(e) => setUrls(e.target.value)} />
      {spend && <p className="small">{spend} <button className="btn" onClick={() => go(true)}>Да, потратить</button></p>}
      {msg && <p className="small" style={{ color: "crimson" }}>{msg}</p>}
      <div><button className="btn" disabled={!name.trim()} onClick={() => go()}>Создать</button>{" "}
        <button className="btn" onClick={() => setOpen(false)}>Отмена</button></div>
    </div>
  );
}

export default function EnginePage() {
  const { id = "" } = useParams();
  const { data, error, reload } = useLoad(() => api.engine(id), [id]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const e = data.engine;
  const rulesets = data.styles.filter((s) => s.params.kind === "rules");  // своды правил — отдельной стопкой, не среди стилей
  const styles = data.styles.filter((s) => s.params.kind !== "rules");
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
        <div className="title-row"><h2>Стили</h2><Help k="engine.styles" /><span className="muted small">{styles.length}</span></div>
        <AddStyle engine={e.id} />
        {styles.length === 0 ? (
          <p className="muted small">Стилей пока нет. Стиль появится, когда скачаем рефы автора во «Входящих» и разберём их.</p>
        ) : (
          <div className="style-grid">{styles.map((st) => <Card key={st.id} st={st} reload={reload} />)}</div>
        )}
      </section>

      {rulesets.length > 0 && (
        <section className="section-tight">
          <div className="title-row"><h2>Своды правил</h2><Help k="engine.rulesets" /><span className="muted small">{rulesets.length}</span></div>
          <ul className="list card ruleset-list">
            {rulesets.map((st) => (
              <li key={st.id} className="row">
                <StyleName id={st.id} name={st.name} onRenamed={reload}><Link to={styleLink(st.id)}>{st.name}</Link></StyleName>
                <span className="small muted">{st.params.gist}</span>
              </li>
            ))}
          </ul>
        </section>
      )}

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
