// Макет доски задач, вопросов и гипотез (studio-ui п. 59, её слова 11.11: «как в фигме… цветами, колоночками… что ключевое,
// что важное, что неважное, что можно добавить потом»). Колонки = task.board, цвет = вид (задача / ждёт тебя / гипотеза).
// Данные knowledge/plan.json. Макет: после её «ок» станет страницей.
import { api, type PlanData, type PlanTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import "./board-mockup.css";

const COLS = [
  { id: "key", name: "Ключевое", sub: "без этого Студия не работает сама" },
  { id: "important", name: "Важное", sub: "следом за ключевым" },
  { id: "later", name: "Потом", sub: "когда дойдём" },
  { id: "idea", name: "Идеи и гипотезы", sub: "попробовать" },
] as const;

const kind = (t: PlanTask) => (t.kind === "hypothesis" ? "hyp" : t.status === "wait" ? "you" : t.status === "work" ? "work" : "task");
const KIND_NAME: Record<string, string> = { hyp: "гипотеза", you: "ждёт тебя", work: "делаю", task: "задача" };

export default function BoardMockup() {
  const { data, error } = useLoad<PlanData>(api.plan);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const live = data.tasks.filter((t) => t.status !== "done" && t.status !== "dropped");
  const done = data.tasks.filter((t) => t.status === "done");
  return (
    <div className="bd">
      <p className="bd-note">Макет доски. Колонки раскладывает Claude — ты двигаешь, если не согласна.</p>
      <div className="bd-legend">
        {Object.entries(KIND_NAME).map(([k, n]) => <span key={k} className={`bd-dot k-${k}`}>{n}</span>)}
      </div>
      <div className="bd-cols">
        {COLS.map((c) => {
          const items = live.filter((t) => (t.board ?? "later") === c.id);
          return (
            <section key={c.id} className={`bd-col c-${c.id}`}>
              <header><h2>{c.name} <i>{items.length}</i></h2><p>{c.sub}</p></header>
              {items.map((t) => (
                <article key={t.id} className={`bd-card k-${kind(t)}`}>
                  <span className="bd-kind">{KIND_NAME[kind(t)]}</span>
                  <b>{t.plain ?? t.title}</b>
                  {t.quote && <q>{t.quote.length > 140 ? `${t.quote.slice(0, 140)}…` : t.quote}</q>}
                  <small>ты сказала {t.said}</small>
                </article>
              ))}
            </section>
          );
        })}
      </div>
      <details className="bd-done"><summary>Сделано · {done.length}</summary>{done.map((t) => <p key={t.id}>✓ {t.title}</p>)}</details>
    </div>
  );
}
