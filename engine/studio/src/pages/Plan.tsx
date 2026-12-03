// «План» (studio-ui п. 53, 56, 57; образцы library/refs/ui-studio): путь А→Д к цели, «ждёт тебя» оранжевым,
// «делает Claude» салатовым (её словами — что это даст), календарь дней = бортовой журнал (план утра + итог вечера),
// ниже одна метка ролика «что с ним сейчас». Статусы ставит Claude. Данные: knowledge/plan.json, ролики из Базы.
import { YouReply } from "./Board";
import "./board.css";
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, img, type PlanData, type VideoRow } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import { ReplyStatus, WaitingMark } from "../ui/ReplyStatus";
import { FindingsList } from "./Findings";
import { Collapse, Limited } from "../ui/Collapse";
import Week from "./Week";

const PATH = [
  { k: "А", t: "Студия собрана", s: "done" },
  { k: "Б", t: "Ролик за 30 минут", s: "now" },
  { k: "В", t: "Правки кнопками", s: "next" },
  { k: "Г", t: "Партия сама по расписанию", s: "next" },
  { k: "Д", t: "Студия работает сама — ты только скидываешь", s: "next" },
];
const hm = (t: string | null) => (t ? new Date(t).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }) : "");
const iso = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const WD = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"];

// одна метка «что с ним сейчас» (п. 53); «нормально» = готов (её слова 11.11)
function videoState(v: VideoRow): { tone: "work" | "you" | "ready"; text: string } {
  const w = v.work && v.work.stage !== "done" ? v.work : null;
  if (w) return { tone: "work", text: `в работе у Claude${w.eta ? (w.overdue ? " · опаздывает" : ` · к ${hm(w.eta)}`) : ""}` };
  if (v.open_notes) return { tone: "work", text: `в работе у Claude · правок ${v.open_notes}` };
  if (v.mark === "best" || v.mark === "good" || v.mark === "ok") return { tone: "ready", text: "готов, можно выкладывать" };
  return { tone: "you", text: "ждёт тебя: посмотреть" };
}

function Calendar({ days, pick, onPick }: { days: PlanData["days"]; pick: string; onPick: (d: string) => void }) {
  const [base, setBase] = useState(() => { const d = new Date(pick); return new Date(d.getFullYear(), d.getMonth(), 1); });
  const have = new Set(days.map((d) => d.date));
  const lead = (base.getDay() + 6) % 7;
  const n = new Date(base.getFullYear(), base.getMonth() + 1, 0).getDate();
  const today = iso(new Date());
  const shift = (m: number) => setBase(new Date(base.getFullYear(), base.getMonth() + m, 1));
  return (
    <div className="pm-cal">
      <div className="pm-cal-head">
        <button onClick={() => shift(-1)} aria-label="Прошлый месяц">‹</button>
        <b>{base.toLocaleDateString("ru-RU", { month: "long", year: "numeric" })}</b>
        <button onClick={() => shift(1)} aria-label="Следующий месяц">›</button>
      </div>
      <div className="pm-cal-grid">
        {WD.map((w) => <span key={w} className="wd">{w}</span>)}
        {Array.from({ length: lead }, (_, i) => <span key={`e${i}`} />)}
        {Array.from({ length: n }, (_, i) => {
          const d = iso(new Date(base.getFullYear(), base.getMonth(), i + 1));
          return (
            <button key={d} className={`${have.has(d) ? "has" : ""} ${d === today ? "today" : ""} ${d === pick ? "on" : ""}`}
              onClick={() => onPick(d)}>{i + 1}</button>
          );
        })}
      </div>
    </div>
  );
}

const STATUS_WORD: Record<string, string> = { work: "делаю", wait: "ждёт тебя", queue: "в очереди", todo: "в очереди", later: "потом", done: "готово", dropped: "снято" };

export default function Plan() {
  const plan = useLoad<PlanData>(api.plan);
  const vids = useLoad(api.videos);
  const last = iso(new Date());
  const [pick, setPick] = useState<string | null>(null);
  const [view, setView] = useState<"day" | "week">("day");
  const [saved, setSaved] = useState("");  // 16.11: после ответа карточка уходит Claude — показать, что ответ сохранён
  if (plan.error) return <Problem error={plan.error} />;
  if (!plan.data) return <p className="muted">Загружаю…</p>;
  const d = plan.data;
  const you = d.tasks.filter((t) => t.status === "wait");
  const now = [...d.tasks.filter((t) => t.status === "work"), ...d.tasks.filter((t) => t.status === "queue").slice(0, 2)];  // 17.11: показываем ≤ 7, остальное за «Ещё N»
  // 14.11: итог дня бывает строкой и в двух записях за дату (13.11 страница падала) — склеиваем в один список
  const same = d.days.filter((x) => x.date === (pick ?? last));
  const asList = (v: unknown): string[] => (Array.isArray(v) ? v : v ? [String(v)] : []);
  const day = same.length ? { ...same[same.length - 1], plan: same.flatMap((x) => asList(x.plan)).slice(-3), done: same.flatMap((x) => asList(x.done)) } : undefined;
  const reels = (vids.data ?? []).flatMap((p) => p.videos).filter((v) => !v.hidden && v.file).slice(0, 6);
  return (
    <div className="pm">
      <div className="pm-tabs"><button className={view === "day" ? "on" : ""} onClick={() => setView("day")}>День</button>
        <button className={view === "week" ? "on" : ""} onClick={() => setView("week")}>Неделя</button></div>
      {view === "week" ? <Week d={d} reload={plan.reload} /> : <>
      <section className="pm-goal">
        <span className="pm-chip">Цель</span>
        <h1>Ролики выходят с Claude лучше, чем одной, — и потоком по скрипту</h1>
        <ol className="pm-road">
          {(d.stages ?? PATH.map((p) => ({ ...p, done_when: "" }))).map((p) => {
            const tasks = d.tasks.filter((t) => t.stage === p.k && t.status !== "dropped");
            return (
              <li key={p.k} className={`pm-stop s-${p.s}`}>
                <b>{p.s === "done" ? "✓" : p.k}</b><span>{p.t}</span>{p.s === "now" && <em>мы здесь</em>}
                {p.done_when && <small className="pm-when">готово, когда {p.done_when}</small>}
                {tasks.length > 0 && <ul className="pm-steps"><Limited items={tasks.filter((t) => t.status !== "done")} limit={5} render={(t) => <li key={t.id} className={`st-${t.status}`}>{t.title}</li>} />
                  {tasks.some((t) => t.status === "done") && <small className="muted">сделано: {tasks.filter((t) => t.status === "done").length}</small>}</ul>}
              </li>
            );
          })}
        </ol>
        <Link className="pm-board" to="/board">Все задачи и идеи — доска →</Link>
      </section>

      <section className="pm-you">
        <h2>Ждёт тебя <i>{you.length}</i></h2>
        {saved && <p className="pm-saved">✓ {saved}</p>}
        {you.length === 0 ? <p>Сейчас ничего — отдыхай.</p> : <Limited items={you} limit={7} render={(t) => <div key={t.id} className="pm-card"><WaitingMark /><Collapse lines={2}>{t.title}</Collapse>
          {/* 16.11 её слова: «я не вижу возможность отвечать в "план" в "ждут тебя"» — тот же ответ/«Убрать», что на доске */}
          <YouReply t={t} onDone={() => { setSaved(`Ответ на «${t.title}» сохранён — карточка ушла Claude в работу`); plan.reload(); }} onDrop={() => api.planStatus(t.id, "dropped").then(plan.reload)} /></div>} />}
      </section>

      <section className="pm-now">
        <h2>Сейчас делает Claude</h2>
        <Limited items={now} limit={7} render={(t) => (
          <div key={t.id} className={`pm-card ${t.status === "work" ? "on" : ""}`}>
            <span>{t.status === "work" ? "делаю" : "следом"}</span>
            {!!t.answers?.length && <ReplyStatus waiting={false} reply={t.reply_status} />}<Collapse lines={2}>{t.title}</Collapse>
          </div>
        )} />
      </section>

      <section className="pm-journal">
        <Calendar days={d.days} pick={pick ?? last} onPick={setPick} />
        <div className="pm-day">
          <h2>{new Date(pick ?? last).toLocaleDateString("ru-RU", { day: "numeric", month: "long", weekday: "long" })}</h2>
          {day ? (
            <div className="pm-day-cols">
              <div><h3>{(pick ?? last) > last ? "План на день" : "План утром"}</h3>{day.plan?.length ? <ul className="pm-dayplan">{day.plan.slice(0, 3).map((x) => {
                // пункт дня — карточка доски (её решение 11.11: план из важных задач доски); старые дни — текстом
                const t = d.tasks.find((z) => z.id === x);
                return t ? <li key={x} className={`st-${t.status}`}><Link to={`/board#${t.id}`}>{t.status === "done" ? <s>{t.title}</s> : t.title}</Link> <small className="muted">{STATUS_WORD[t.status] ?? ""}</small></li> : <li key={x}>{x}</li>;
              })}</ul> : <p className="muted">не записан</p>}</div>
              <div><h3>{day.date === new Date().toLocaleDateString("sv-SE") ? "Сделано сегодня (итог дня — ночью, в 00:05)" : "Итог дня"}</h3>{day.done?.length ? <ul>{day.done.map((x) => <li key={x}>{x}</li>)}</ul> : <p className="muted">ещё нет</p>}</div>
            </div>
          ) : <p className="muted">В этот день записей нет.</p>}
          {day?.tomorrow && <p><b>Завтра главное:</b> {day.tomorrow}</p>}
        </div>
      </section>

      <h2 className="pm-h">Ролики: что с ними сейчас</h2>
      <section className="pm-reels">
        {!vids.data && <p className="muted">Загружаю ролики…</p>}
        {reels.map((v) => {
          const st = videoState(v);
          return (
            <a key={v.id} className="pm-reel" href={`/video/${encodeURIComponent(v.id)}`}>
              {v.cover ? <img src={img(v.cover)} alt="" /> : <div className="pm-noimg" />}
              <b>{v.title}</b>
              <span className={`pm-tag t-${st.tone}`}>{st.text}</span>
            </a>
          );
        })}
      </section>
      <h2 className="pm-h" style={{ marginTop: 24 }}>Выводы исследований</h2>
      <FindingsList page="plan" />
      </>}
    </div>
  );
}
