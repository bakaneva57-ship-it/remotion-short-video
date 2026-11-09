// Очередь: что ждёт и что сделано (события задач из Базы).
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

export default function Queue() {
  const { data, error, reload } = useLoad(api.jobs);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <h1>Очередь</h1>
        <p>Шаги конвейера идут в фоне по одному — так рендеру хватает памяти. Обработчик очереди запускается вместе со Студией
          (<code>tools/factory studio</code>); без Студии — командой <code>tools/factory jobs worker</code>.</p>
      </header>
      <section className="section">
        <div className="row" style={{ justifyContent: "space-between", marginBottom: 16 }}>
          <h2>Ждут: {data.waiting.length}</h2>
          <button onClick={reload}>Обновить</button>
        </div>
        {data.waiting.length > 0 && (
          <ul className="list panel">
            {data.waiting.map((w) => <li key={w.id}>{w.step} <span className="muted small">{w.args.join(" ")}</span></li>)}
          </ul>
        )}
      </section>
      <section className="section">
        <h2>Заказы из Студии</h2>
        <ul className="list">
          {data.orders.map((o) => (
            <li key={o.id} className="row">
              <span className="muted small">{o.time.slice(5, 16).replace("T", " ")}</span>
              <span>{o.subject} <span className="muted small">({o.kind}, {o.items})</span></span>
              <span className={o.stage === "готово" ? "status-ok small" : "small"}>{o.stage}{o.note ? `: ${o.note}` : ""}</span>
            </li>
          ))}
        </ul>
      </section>
      <section className="section">
        <h2>Бортовой журнал</h2>
        <ul className="list">
          {data.journal.map((j) => (
            <li key={j.id} className="row">
              <span className="muted small">{j.time.slice(5, 16).replace("T", " ")}</span>
              <span className="small">{j.type}</span>
              <span className="muted small">{j.subject}</span>
              <span className="small">{j.text}</span>
            </li>
          ))}
        </ul>
      </section>
      <section className="section">
        <h2>Последние задачи</h2>
        <ul className="list">
          {data.recent.map((e) => (
            <li key={e.id} className="row">
              <span className="muted small">{e.time.slice(0, 16).replace("T", " ")}</span>
              <span>{String(e.data.step)}</span>
              <span className={e.type === "job.failed" ? "status-fail small" : e.type === "job.finished" ? "status-ok small" : "small"}>
                {e.type === "job.failed" ? `ошибка: ${String(e.data.error ?? "").slice(0, 120)}` : e.type === "job.finished" ? `готово за ${e.data.seconds} с` : "началось"}
              </span>
            </li>
          ))}
        </ul>
      </section>
    </>
  );
}
