// Макет нового «Плана» (studio-ui п. 53, 56; образцы library/refs/ui-studio): путь А→Д к цели, «ждёт тебя» оранжевым,
// «Claude делает» салатовым, итог дня 3 строки, статусы ставит Claude; ниже — образец метки ролика «что с ним сейчас».
// Данные настоящие (knowledge/plan.json, ролики из Базы). Макет: после её «ок» заменит /plan и колонки «Разговорных».
import { api, img, type PlanData, type VideoRow } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan-mockup.css";

const PATH = [
  { k: "А", t: "Студия собрана", s: "done" },
  { k: "Б", t: "Ролик за 30 минут", s: "now" },
  { k: "В", t: "Правки кнопками", s: "next" },
  { k: "Г", t: "Партия сама по расписанию", s: "next" },
  { k: "Д", t: "Студия работает сама — ты только скидываешь", s: "next" },
];
const hm = (t: string | null) => (t ? new Date(t).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" }) : "");

// одна метка «что с ним сейчас» (п. 53)
function videoState(v: VideoRow): { tone: "work" | "you" | "ready"; text: string } {
  const w = v.work && v.work.stage !== "done" ? v.work : null;
  if (w) return { tone: "work", text: `в работе у Claude${w.eta ? (w.overdue ? " · опаздывает" : ` · к ${hm(w.eta)}`) : ""}` };
  if (v.open_notes) return { tone: "work", text: `в работе у Claude · правок ${v.open_notes}` };
  if (v.mark === "best" || v.mark === "good" || v.mark === "ok") return { tone: "ready", text: "готов, можно выкладывать" };
  return { tone: "you", text: "ждёт тебя: посмотреть" };
}

export default function PlanMockup() {
  const plan = useLoad<PlanData>(api.plan);
  const vids = useLoad(api.videos);
  if (plan.error) return <Problem error={plan.error} />;
  if (!plan.data || !vids.data) return <p className="muted">Загружаю…</p>;
  const d = plan.data;
  const you = d.tasks.filter((t) => t.status === "wait");
  const now = [...d.tasks.filter((t) => t.status === "work"), ...d.tasks.filter((t) => t.status === "queue").slice(0, 2)];
  const last = d.days[d.days.length - 1];
  const reels = (vids.data ?? []).flatMap((p) => p.videos).filter((v) => !v.hidden && v.file).slice(0, 6);
  return (
    <div className="pm">
      <p className="pm-note">Макет. Статусы ставит Claude — у тебя кнопок нет.</p>

      <section className="pm-goal">
        <span className="pm-chip">Цель</span>
        <h1>Студия работает сама: ты скидываешь — получаешь ролик</h1>
        <ol className="pm-road">
          {PATH.map((p) => (
            <li key={p.k} className={`pm-stop s-${p.s}`}>
              <b>{p.k}</b><span>{p.t}</span>{p.s === "now" && <em>мы здесь</em>}
            </li>
          ))}
        </ol>
      </section>

      <section className="pm-you">
        <h2>Ждёт тебя <i>{you.length}</i></h2>
        {you.length === 0 ? <p>Сейчас ничего — отдыхай.</p> : you.map((t) => <div key={t.id} className="pm-card">{t.title}</div>)}
      </section>

      <section className="pm-now">
        <h2>Сегодня делает Claude</h2>
        {now.map((t) => (
          <div key={t.id} className={`pm-card ${t.status === "work" ? "on" : ""}`}>
            <span>{t.status === "work" ? "делаю" : "следом"}</span>{t.title}
          </div>
        ))}
      </section>

      <section className="pm-day">
        <h2>Итог дня</h2>
        <ul>{(last?.done ?? []).slice(0, 3).map((x) => <li key={x}>{x}</li>)}</ul>
        <p><b>Завтра главное:</b> {d.focus.title}</p>
        <details><summary>Прошлые дни</summary>{[...d.days].reverse().slice(1).map((x) => <p key={x.date}>{x.date}: {x.done.slice(0, 3).join("; ")}</p>)}</details>
      </section>

      <h2 className="pm-h">«Разговорные»: одна метка у ролика</h2>
      <section className="pm-reels">
        {reels.map((v) => {
          const st = videoState(v);
          return (
            <div key={v.id} className="pm-reel">
              {v.cover ? <img src={img(v.cover)} alt="" /> : <div className="pm-noimg" />}
              <b>{v.title}</b>
              <span className={`pm-tag t-${st.tone}`}>{st.text}</span>
            </div>
          );
        })}
      </section>
    </div>
  );
}
