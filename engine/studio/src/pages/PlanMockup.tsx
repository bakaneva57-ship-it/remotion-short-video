// Макет «Плана» по её образцам дизайна (library/refs/ui-studio, 11.11 вечер): цвет = вид дела, крупные цифры, короткие подписи,
// скруглённые карточки, лента дней. Данные настоящие (knowledge/plan.json). Это макет: после её «ок» заменит страницу /plan.
import { api, type PlanData } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan-mockup.css";

const ST: Record<string, { label: string; tone: string }> = {
  work: { label: "В работе", tone: "sun" }, queue: { label: "В очереди", tone: "lilac" }, wait: { label: "Ждёт вас", tone: "pink" },
  done: { label: "Готово", tone: "lime" }, later: { label: "Потом", tone: "sky" },
};
const dm = (d: string) => new Date(d).toLocaleDateString("ru-RU", { day: "numeric", month: "long" });

export default function PlanMockup() {
  const { data, error } = useLoad<PlanData>(api.plan);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const by = (s: string) => data.tasks.filter((t) => t.status === s);
  return (
    <div className="pm">
      <section className="pm-focus">
        <span className="pm-chip">Главное на {dm(data.focus.date)}</span>
        <h1>{data.focus.title}</h1>
        <p>{data.focus.why}</p>
      </section>

      <section className="pm-stats">
        {(["work", "queue", "wait", "done"] as const).map((s) => (
          <div key={s} className={`pm-stat t-${ST[s].tone}`}><b>{by(s).length}</b><span>{ST[s].label}</span></div>
        ))}
      </section>

      <h2 className="pm-h">Цели</h2>
      <section className="pm-goals">
        {data.goals.map((g, i) => (
          <div key={g.title} className={`pm-goal t-${["lime", "lilac", "sun", "pink", "sky"][i % 5]}`}>
            <div className="pm-goal-top"><b>{g.progress}%</b><span>{g.title}</span></div>
            <div className="pm-bar"><i style={{ width: `${g.progress}%` }} /></div>
            <p>{g.note}</p>
          </div>
        ))}
      </section>

      <h2 className="pm-h">Задачи</h2>
      <section className="pm-board">
        {(["work", "queue", "wait", "later"] as const).map((s) => by(s).length > 0 && (
          <div key={s} className="pm-col">
            <span className={`pm-pill t-${ST[s].tone}`}>{ST[s].label} · {by(s).length}</span>
            {by(s).map((t) => (
              <div key={t.id} className={`pm-task t-${ST[s].tone}`}>
                <b>{t.title}</b>
                {t.quote && <q>{t.quote}</q>}
              </div>
            ))}
          </div>
        ))}
      </section>

      <h2 className="pm-h">Дни</h2>
      <section className="pm-days">
        {[...data.days].reverse().slice(0, 5).map((d) => (
          <div key={d.date} className="pm-day">
            <span className="pm-dot" />
            <div className="pm-day-card">
              <span className="pm-chip dark">{dm(d.date)}</span>
              <ul>{d.done.map((x) => <li key={x}>{x}</li>)}</ul>
              {d.tomorrow && <p className="pm-next">Дальше: {d.tomorrow}</p>}
            </div>
          </div>
        ))}
      </section>
    </div>
  );
}
