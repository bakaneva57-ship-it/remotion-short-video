// Главная: что ждёт решения, что делает очередь, что нового в Базе.
import { Link } from "react-router-dom";
import { api } from "../api";
import { Pencil } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

const KIND: Record<string, string> = {
  "reference.added": "добавлен реф", "analysis.done": "разбор", "footage.analyzed": "разбор исходников",
  "rule.approved": "правило утверждено", "rule.rejected": "правило отклонено", "event.retracted": "исправление",
  "error.found": "ошибка записана", "feedback.said": "правка", "decision.recorded": "решение", "shot.detected": "план",
  "spend.made": "трата", "research.recorded": "исследование",
};

// Понятное название записи: имя, заголовок, цитата или причина — а не технический id.
function label(e: { subject: string; data: Record<string, unknown> }): string {
  const d = typeof e.data === "string" ? (JSON.parse(e.data) as Record<string, unknown>) : e.data;
  const text = d.name ?? d.title ?? d.quote ?? d.symptom ?? d.reason ?? d.topic ?? d.author;
  const kind = d.kind ? `${String(d.kind)}: ` : "";
  return text ? `${kind}${String(text)}`.slice(0, 140) : `${kind}${e.subject}`;
}

export default function Home() {
  const { data, error } = useLoad(api.overview);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const s = data.stats as Record<string, number>;
  const pending = data.pending_rules;
  return (
    <>
      <header className="page-head">
        <h1>Что сегодня на столе</h1>
        <p>Здесь собрано то, что ждёт вашего решения, что сейчас делает завод и что нового записано в Базу.</p>
      </header>

      <section className="section">
        <h2>{pending.length ? <Pencil>Ждёт вашего решения</Pencil> : "Ждёт вашего решения"}</h2>
        {pending.length === 0 ? (
          <div className="empty-state">
            <strong>Новых правил на утверждение нет</strong>
            Когда ферма заметит повторяющиеся правки, предложение появится здесь и в Базе.
          </div>
        ) : (
          <ul className="list panel">
            {pending.map((r) => (
              <li key={r.id}>
                <span className="pencil-text">{r.id}</span>
                <span>{r.text}</span>
                <Link to="/base" className="small">Решить в Базе</Link>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="section grid-2">
        <div>
          <h2 style={{ marginBottom: 16 }}>Очередь</h2>
          {data.jobs.length === 0 ? (
            <p className="muted">Задач ещё не было.</p>
          ) : (
            <ul className="list">
              {data.jobs.map((j) => (
                <li key={j.id} className="row">
                  <span className="muted small">{j.time.slice(11, 16)}</span>
                  <span>{String(j.data.step)}</span>
                  <span className={j.type === "job.failed" ? "status-fail small" : j.type === "job.finished" ? "status-ok small" : "small"}>
                    {j.type === "job.failed" ? "ошибка" : j.type === "job.finished" ? `готово за ${j.data.seconds} с` : "началось"}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
        <div>
          <h2 style={{ marginBottom: 16 }}>Новое в Базе</h2>
          <ul className="list">
            {data.recent.map((e) => (
              <li key={e.id}>
                <span className="small muted">{e.time.slice(0, 10)} — {KIND[e.type] ?? e.type}</span>
                <span>{label(e)}</span>
              </li>
            ))}
          </ul>
        </div>
      </section>

      <section className="section">
        <h2>В Базе сейчас</h2>
        <div className="numbers">
          <div><b>{s.styles}</b><span>стилей</span></div>
          <div><b>{s.patterns}</b><span>паттернов</span></div>
          <div><b>{s.rules}</b><span>правил</span></div>
          <div><b>{s.errors}</b><span>ошибок-уроков</span></div>
          <div><b>{s.feedback}</b><span>ваших правок</span></div>
          <div><b>{s.refs}</b><span>рефов</span></div>
          <div><b>{s.events}</b><span>записей всего</span></div>
        </div>
      </section>
    </>
  );
}
