// «План»: ключевая задача, её задачи и гипотезы со статусами, итоги дней, цели (её решение 11.11, rules/studio-ui.md п. 37).
// Данные — knowledge/plan.json; Claude дописывает итог дня в конце чата, она меняет статус кнопкой (→ событие в Базе).
import { useState } from "react";
import { api, type PlanTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const STATUS: [PlanTask["status"], string][] = [
  ["work", "В работе"], ["queue", "В очереди"], ["wait", "Ждёт вас"], ["later", "Отложено"], ["done", "Сделано"], ["dropped", "Отменено"],
];
const day = (d: string) => new Date(d).toLocaleDateString("ru-RU", { day: "numeric", month: "long" });

export default function Plan() {
  const { data, error, reload } = useLoad(api.plan);
  const [busy, setBusy] = useState("");
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const setStatus = (id: string, s: string) => { setBusy(id); api.planTask(id, s).then(reload).finally(() => setBusy("")); };
  const open = data.tasks.filter((t) => !["done", "dropped"].includes(t.status));
  const closed = data.tasks.filter((t) => ["done", "dropped"].includes(t.status));
  const task = (t: PlanTask) => (
    <li key={t.id} className={`plan-task st-${t.status}`}>
      <div>
        <b>{t.title}</b>
        <p className="small muted">{t.quote ? `«${t.quote}» · ` : ""}сказано {t.said}</p>
      </div>
      <select value={t.status} disabled={busy === t.id} onChange={(e) => setStatus(t.id, e.target.value)} aria-label={`Статус: ${t.title}`}>
        {STATUS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}
      </select>
    </li>
  );
  return (
    <>
      <header className="page-head">
        <h1>План</h1>
        <p>Всё, что вы поручали, и где оно сейчас. В конце каждого чата Claude дописывает итог дня и главное на завтра.</p>
      </header>

      <section className="plan-focus">
        <span className="small muted">Главное на {day(data.focus.date)}</span>
        <h2>{data.focus.title}</h2>
        <p className="small muted">{data.focus.why}</p>
      </section>

      <div className="plan-grid">
        <section className="section">
          <h2>Ваши задачи <span className="muted small">{open.length} открыто</span></h2>
          {STATUS.filter(([k]) => !["done", "dropped"].includes(k)).map(([k, l]) => {
            const part = open.filter((t) => t.status === k);
            return part.length ? <div key={k}><h3 className="plan-h3">{l}</h3><ul className="plan-list">{part.map(task)}</ul></div> : null;
          })}
          {closed.length > 0 && (
            <details><summary className="small muted">Сделано и отменено ({closed.length})</summary><ul className="plan-list">{closed.map(task)}</ul></details>
          )}
        </section>

        <aside>
          <section className="section">
            <h2>Цели на 1–3 месяца</h2>
            <ul className="plan-list">
              {data.goals.map((g) => (
                <li key={g.title} className="plan-goal">
                  <span>{g.title}</span>
                  <span className="plan-bar" role="img" aria-label={`${g.progress} %`}><i style={{ width: `${g.progress}%` }} /></span>
                  <span className="small muted">{g.progress} % · {g.note}</span>
                </li>
              ))}
            </ul>
          </section>
          <section className="section">
            <h2>Итоги дней</h2>
            {data.days.map((d) => (
              <div key={d.date} className="plan-day">
                <h3>{day(d.date)}</h3>
                <ul>{d.done.map((x) => <li key={x}>{x}</li>)}</ul>
                <p className="small"><span className="muted">Дальше:</span> {d.tomorrow}</p>
              </div>
            ))}
          </section>
        </aside>
      </div>
    </>
  );
}
