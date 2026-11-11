// Доска задач и идей (studio-ui п. 59–60; research/2026-11-11-доска-задач-smart.md): колонки по важности, карточки
// перетаскиваются (HTML5) или переносятся меню «→»; заголовок коротко по SMART, «готово, когда…», этап пути, её слова свёрнуты.
// Статус и цвет ставит Claude. Данные knowledge/plan.json.
import { useState } from "react";
import { api, type PlanData, type PlanTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import "./board.css";

export const COLS = [
  { id: "key", name: "Ключевое", sub: "без этого Студия не работает сама" },
  { id: "important", name: "Важное", sub: "следом за ключевым" },
  { id: "later", name: "Потом", sub: "когда дойдём" },
  { id: "idea", name: "Идеи и гипотезы", sub: "попробовать" },
] as const;

const kind = (t: PlanTask) =>
  t.status === "done" ? "done" : t.status === "wait" ? "you" : t.status === "work" ? "work" : t.kind === "hypothesis" || t.kind === "idea" ? "hyp" : "task";
const KIND_NAME: Record<string, string> = { work: "делаю", you: "ждёт тебя", task: "в очереди", hyp: "идея", done: "сделано" };

function Card({ t, onMove }: { t: PlanTask; onMove: (id: string, board: string) => void }) {
  const k = kind(t);
  return (
    <article className={`bd-card k-${k}`} draggable onDragStart={(e) => e.dataTransfer.setData("text/plain", t.id)}>
      <div className="bd-top">
        <span className="bd-kind">{KIND_NAME[k]}</span>
        {t.stage && <span className="bd-stage" title="этап пути">этап {t.stage}</span>}
        <select className="bd-move" value="" aria-label="Перенести в колонку" onChange={(e) => e.target.value && onMove(t.id, e.target.value)}>
          <option value="">→</option>
          {COLS.filter((c) => c.id !== (t.board ?? "later")).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
      </div>
      <b>{t.title}</b>
      {t.done_when && <span className="bd-when">готово, когда: {t.done_when}</span>}
      {t.quote && t.quote !== t.title && <details><summary>твои слова · {t.said}</summary><q>{t.quote}</q></details>}
    </article>
  );
}

export default function Board() {
  const { data, error, reload } = useLoad<PlanData>(api.plan);
  const [over, setOver] = useState<string | null>(null);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const move = (id: string, board: string) => api.planBoard(id, board).then(reload, () => undefined);
  const live = data.tasks.filter((t) => t.status !== "dropped");
  const order = (t: PlanTask) => ["work", "wait", "queue", "todo", "later", "done"].indexOf(t.status);
  return (
    <div className="bd">
      <header className="bd-head">
        <h1>Задачи и идеи</h1>
        <div className="bd-legend">
          {Object.entries(KIND_NAME).map(([k, n]) => <span key={k} className={`bd-dot k-${k}`}>{n}</span>)}
        </div>
      </header>
      <p className="bd-note">Цвет и статус ставит Claude. Карточку можно перетащить мышкой или нажать «→» и выбрать колонку.</p>
      <div className="bd-cols">
        {COLS.map((c) => {
          const items = live.filter((t) => (t.board ?? "later") === c.id).sort((a, b) => order(a) - order(b));
          const open = items.filter((t) => t.status !== "done").length;
          return (
            <section key={c.id} className={`bd-col c-${c.id} ${over === c.id ? "over" : ""}`}
              onDragOver={(e) => { e.preventDefault(); setOver(c.id); }} onDragLeave={() => setOver(null)}
              onDrop={(e) => { e.preventDefault(); setOver(null); const id = e.dataTransfer.getData("text/plain"); if (id) move(id, c.id); }}>
              <header><h2>{c.name} <i>{open}</i></h2><p>{c.sub}</p></header>
              {items.map((t) => <Card key={t.id} t={t} onMove={move} />)}
            </section>
          );
        })}
      </div>
    </div>
  );
}
