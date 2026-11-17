import { VoiceTextarea } from "../ui/VoiceField";
// Вид «Неделя» на «Плане» (карточка t-week-timeline, её слова 17.11): 7 колонок пн–вс, у каждого дня ключевая задача,
// «достигнута», что сделала она и Claude, внизу итог недели и график сделанного по дням. Данные: plan.json (days, tasks.done_at, week).
import { useEffect, useState } from "react";
import { api, type PlanData } from "../api";
import { Collapse } from "../ui/Collapse";

const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const monday = (d: Date) => { const m = new Date(d.getFullYear(), d.getMonth(), d.getDate()); m.setDate(m.getDate() - ((m.getDay() + 6) % 7)); return m; };
const WD = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"];
const asList = (v: unknown): string[] => (Array.isArray(v) ? v : v ? [String(v)] : []);

function Field({ value, placeholder, onSave, rows = 2 }: { value: string; placeholder: string; onSave: (v: string) => void; rows?: number }) {
  const [v, setV] = useState(value);
  useEffect(() => setV(value), [value]);
  return <VoiceTextarea className="wk-field" rows={rows} value={v} placeholder={placeholder} onValueChange={setV} onDictated={(next) => onSave(next)} onBlur={() => v !== value && onSave(v)} />;
}

export default function Week({ d, reload }: { d: PlanData; reload: () => void }) {
  const [off, setOff] = useState(0);
  const mon = monday(new Date());
  mon.setDate(mon.getDate() + off * 7);
  const days = Array.from({ length: 7 }, (_, i) => { const x = new Date(mon); x.setDate(mon.getDate() + i); return x; });
  const key = iso(mon), today = iso(new Date());
  const marks = d.week?.marks ?? {};
  const save = (kind: string, k: string, v: unknown) => api.planWeek(kind, k, v).then(reload);

  const info = days.map((x) => {
    const date = iso(x);
    const recs = d.days.filter((r) => r.date === date);
    const planIds = recs.flatMap((r) => asList(r.plan));
    const firstTask = d.tasks.find((t) => t.id === planIds[0]);
    const doneTasks = d.tasks.filter((t) => t.done_at === date);
    const text = recs.flatMap((r) => asList(r.done));
    const mk = marks[date] ?? {};
    const keyTitle = mk.key ?? recs.map((r) => r.focus).filter(Boolean).pop() ?? firstTask?.title ?? "";
    return { x, date, doneTasks, text, mk, keyTitle, count: doneTasks.length + text.length };
  });
  const max = Math.max(1, ...info.map((i) => i.count));
  const reached = info.filter((i) => i.mk.reached === true).length;
  const marked = info.filter((i) => i.mk.reached != null).length;
  const range = `${days[0].toLocaleDateString("ru-RU", { day: "numeric", month: "long" })} – ${days[6].toLocaleDateString("ru-RU", { day: "numeric", month: "long" })}`;

  return (
    <section className="wk">
      <div className="wk-head">
        <button onClick={() => setOff(off - 1)} aria-label="Прошлая неделя">‹</button>
        <h2>{off === 0 ? "Эта неделя" : off === -1 ? "Прошлая неделя" : "Неделя"} <small>{range}</small></h2>
        <button onClick={() => setOff(off + 1)} disabled={off >= 1} aria-label="Следующая неделя">›</button>
        {off !== 0 && <button className="wk-now" onClick={() => setOff(0)}>к этой</button>}
        <span className="wk-score">ключевая достигнута: <b>{reached}</b> из {marked || 0} отмеченных</span>
      </div>
      <div className="wk-grid">
        {info.map((i, n) => (
          <div key={i.date} className={`wk-day ${i.date === today ? "today" : ""} ${n === 6 ? "sun" : ""} ${i.mk.reached === true ? "ok" : i.mk.reached === false ? "no" : ""}`}>
            <h3>{WD[n]} <small>{i.x.getDate()}</small></h3>
            {n === 6 && <p className="wk-rest">Ты не работаешь, работает Claude</p>}
            <div className="wk-key"><b>Ключевая</b>
              <Field value={i.keyTitle} placeholder="не записана" onSave={(v) => save("key", i.date, v)} />
              <div className="wk-reach">
                <button className={i.mk.reached === true ? "on" : ""} onClick={() => save("reached", i.date, i.mk.reached === true ? null : true)}>Достигли</button>
                <button className={i.mk.reached === false ? "off" : ""} onClick={() => save("reached", i.date, i.mk.reached === false ? null : false)}>Нет</button>
              </div>
            </div>
            <div className="wk-who you"><b>Сделала ты</b>
              <Field value={i.mk.you ?? ""} placeholder="напиши, что сделала" onSave={(v) => save("you", i.date, v)} />
            </div>
            <div className="wk-who ai"><b>Сделал Claude {i.count > 0 && <i>{i.count}</i>}</b>
              {i.count === 0 ? <p className="muted">пока ничего</p> : (
                <Collapse lines={4}>
                  <ul>{i.doneTasks.map((t) => <li key={t.id}>{t.title}</li>)}{i.text.map((t, k) => <li key={k}>{t}</li>)}</ul>
                </Collapse>
              )}
            </div>
          </div>
        ))}
      </div>
      <div className="wk-bottom">
        <div className="wk-sum"><b>Итог недели</b>
          <Field rows={4} value={d.week?.summary?.[key] ?? ""} placeholder="Что получилось, что нет, что берём на следующую неделю" onSave={(v) => save("summary", key, v)} />
        </div>
        <div className="wk-chart"><b>Сделано по дням</b>
          <div className="wk-bars">
            {info.map((i, n) => (
              <div key={i.date} className="wk-bar" title={`${i.count}`}>
                <span className="wk-num">{i.count || ""}</span>
                <i style={{ height: `${(i.count / max) * 100}%` }} className={i.date === today ? "today" : ""} />
                <em>{WD[n].slice(0, 2)}</em>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}
