import { VoiceTextarea } from "../ui/VoiceField";
// Доска задач и идей (studio-ui п. 59–60; research/2026-11-11-доска-задач-smart.md): общее пространство её и Claude.
// Колонки её: создать, переименовать, перекрасить, переставить (перетащить заголовок), удалить пустую (её решение 11.11).
// Карточки перетаскиваются или переносятся «→»; служебные задачи Claude свёрнуты внизу. Идея из пузыря появляется сразу
// (событие «plan-changed»). Данные knowledge/plan.json (columns, tasks).
import { Link, useLocation } from "react-router-dom";
import { ReplyStatus, WaitingMark } from "../ui/ReplyStatus";
import { useEffect, useState } from "react";
import { api, type PlanColumn, type PlanData, type PlanTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { Collapse, Limited } from "../ui/Collapse";
import { ColorPick, useColors } from "../ui/ColorPick";
import "./plan.css";
import "./board.css";

const PALETTE = ["#141414", "#f4f9e6", "#e3f0ff", "#efeaff", "#fff1e6", "#ffe8ef", "#e6f7f1", "#fff7c2"];
const isOpen = (t: PlanTask) => !["done", "later", "dropped"].includes(t.status);
const dark = (c: string) => c === "#141414";

const kind = (t: PlanTask) =>
  t.status === "done" ? "done" : t.status === "wait" ? "you" : t.status === "work" ? "work" : t.kind === "hypothesis" || t.kind === "idea" ? "hyp" : "task";
const KIND_NAME: Record<string, string> = { work: "делаю", you: "ждёт тебя", task: "в очереди", hyp: "идея", done: "сделано" };

// 16.11 её просьба: «под "ждёт тебя" возможность ответить на вопрос или убрать его — чтобы не копить лишние задачи»
export function YouReply({ t, onDone, onDrop }: { t: PlanTask; onDone: () => void; onDrop: () => void }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const q = t.ask ?? (t.note ? t.note.split(" · ").pop() : "");
  const send = () => { setBusy(true); api.planAnswer(t.id, text).then(() => { setText(""); onDone(); }, (e: Error) => alert(`Ответ не сохранился: ${e.message}`)).finally(() => setBusy(false)); };
  return (
    <div className="bd-reply">
      {q && <span className="bd-ask">{q}</span>}
      <VoiceTextarea rows={2} value={text} placeholder="Ваш ответ — карточка вернётся Claude" onValueChange={setText}
        onKeyDown={(e) => { if (e.key === "Enter" && (e.metaKey || e.ctrlKey) && text.trim()) send(); }} />
      <div className="bd-reply-btns">
        <button disabled={busy || !text.trim()} onClick={send}>Отправить</button>
        <button className="bd-drop" disabled={busy} onClick={onDrop} title="Задача лишняя — убрать с доски (можно вернуть внизу)">Убрать</button>
      </div>
    </div>
  );
}

function Card({ t, cols, color, onColor, onMove, onDrop, onAnswered, onRemove, onClose }: { t: PlanTask; color?: string; onColor: (c: string) => void; cols: PlanColumn[]; onMove: (id: string, board: string) => void; onDrop: (t: PlanTask) => void;
  onAnswered: () => void; onRemove: (t: PlanTask) => void; onClose: (t: PlanTask) => void }) {
  const k = kind(t);
  return (
    <article id={t.id} className={`bd-card k-${k}${location.hash === `#${t.id}` ? " bd-hit" : ""}`} draggable style={color ? { background: color } : undefined} onDragStart={(e) => e.dataTransfer.setData("text/plain", t.id)}>
      <div className="bd-top">
        {k === "you" ? <WaitingMark text="Ждёт тебя" /> : <span className="bd-kind">{KIND_NAME[k]}</span>}
        {t.stage && <span className="bd-stage" title="этап пути">этап {t.stage}</span>}
        <ColorPick value={color} onPick={onColor} />
        <select className="bd-move" value="" aria-label="Перенести в колонку" onChange={(e) => e.target.value && onMove(t.id, e.target.value)}>
          <option value="">→</option>
          {cols.filter((c) => c.id !== (t.board ?? "later")).map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
        </select>
        {t.status !== "done" && !t.merged_into && <button className="bd-close" title="Отметить задачу выполненной" onClick={() => onClose(t)}>Закрыть</button>}
        <button className="bd-del" onClick={() => onDrop(t)} aria-label={`Удалить «${t.title}»`} title="Удалить (можно вернуть внизу)">✕</button>
      </div>
      <b>{t.title}</b>
      {t.closed_where && t.status === "done" && <small>{t.closed_where}</small>}
      {t.deferred_reason && t.status === "later" && <small>{t.deferred_reason}</small>}
      {t.merged_into ? <Link to={`#${t.merged_into}`}>Основная карточка</Link>
        : t.status === "later" && <button className="kit-link" onClick={() => onRemove(t)}>Вернуть в открытые</button>}
      {t.status !== "wait" && !!t.answers?.length && <ReplyStatus waiting={false} reply={t.reply_status} />}
      {t.done_when && <Collapse lines={2} className="bd-when">готово, когда: {t.done_when}</Collapse>}
      {k === "you" && <YouReply t={t} onDone={onAnswered} onDrop={() => onRemove(t)} />}
      {t.quote && t.quote !== t.title && <details><summary>твои слова · {t.said}</summary><q>{t.quote}</q></details>}
    </article>
  );
}

export default function Board() {
  const { data, error, reload } = useLoad<PlanData>(api.plan);
  const { colors, set: setColor } = useColors();
  const { hash } = useLocation();
  const [openOnly, setOpenOnly] = useState(true);
  const [over, setOver] = useState<string | null>(null);
  const [msg, setMsg] = useState("");
  useEffect(() => {
    window.addEventListener("plan-changed", reload);
    return () => window.removeEventListener("plan-changed", reload);
  }, [reload]);
  const target = data?.tasks.find((t) => `#${t.id}` === hash);
  useEffect(() => {
    if (!target) return;
    const el = document.getElementById(target.id);
    el?.closest("details")?.setAttribute("open", "");
    el?.scrollIntoView({ block: "center" });
  }, [target, openOnly]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const cols = data.columns ?? [];
  const fail = (e: Error) => { setMsg(e.message); setTimeout(() => setMsg(""), 4000); };
  // удалить карточку (её просьба 11.11: «если вдруг случайно добавила»): не стирается, уходит в «Удалённые» с «Вернуть»
  const drop1 = (t: PlanTask) => { if (confirm(`Удалить «${t.title}»?`)) api.planStatus(t.id, "dropped").then(reload, fail); };
  const remove1 = (t: PlanTask) => api.planStatus(t.id, "dropped").then(reload, fail);  // «Убрать» у «ждёт тебя» — без подтверждения, вернуть можно внизу
  const close = (t: PlanTask) => {
    const where = prompt("Где сделано? Можно оставить пустым.");
    if (where !== null) api.planStatus(t.id, "done", where).then(reload, fail);
  };
  const back = (t: PlanTask) => api.planStatus(t.id, "queue").then(reload, fail);
  const move = (id: string, board: string) => api.planBoard(id, board).then(reload, fail);
  const saveCols = (next: PlanColumn[]) => api.planColumns(next).then(reload, fail);
  const addCol = () => {
    const name = window.prompt("Название новой колонки");
    if (name?.trim()) saveCols([...cols, { id: `c-${Date.now()}`, name: name.trim(), color: PALETTE[cols.length % PALETTE.length] }]);
  };
  const rename = (c: PlanColumn) => {
    const name = window.prompt("Новое название колонки", c.name);
    if (name?.trim()) saveCols(cols.map((x) => (x.id === c.id ? { ...x, name: name.trim() } : x)));
  };
  const recolor = (c: PlanColumn) =>
    saveCols(cols.map((x) => (x.id === c.id ? { ...x, color: PALETTE[(PALETTE.indexOf(x.color) + 1) % PALETTE.length] } : x)));
  const remove = (c: PlanColumn) => window.confirm(`Удалить колонку «${c.name}»?`) && saveCols(cols.filter((x) => x.id !== c.id));
  const reorder = (from: string, to: string) => {
    const next = cols.filter((x) => x.id !== from);
    next.splice(next.findIndex((x) => x.id === to), 0, cols.find((x) => x.id === from)!);
    saveCols(next);
  };
  const drop = (e: React.DragEvent, colId: string) => {
    e.preventDefault(); setOver(null);
    const v = e.dataTransfer.getData("text/plain");
    if (v.startsWith("col:")) { if (v.slice(4) !== colId) reorder(v.slice(4), colId); } else if (v) move(v, colId);
  };
  const live = data.tasks.filter((t) => t.status !== "dropped");
  const mine = live.filter((t) => t.internal && !openOnly);
  const order = (t: PlanTask) => ["work", "wait", "queue", "todo", "later", "done"].indexOf(t.status);
  return (
    <div className="bd">
      <header className="bd-head">
        <h1>Задачи и идеи</h1>
        <div className="bd-legend">
          {Object.entries(KIND_NAME).map(([k, n]) => <span key={k} className={`bd-dot k-${k}`}>{n}</span>)}
        </div>
        <button aria-pressed={openOnly} onClick={() => setOpenOnly(!openOnly)}>
          {openOnly ? `Открытые · ${live.filter(isOpen).length}` : "Все карточки"}
        </button>
        <button className="bd-add" onClick={addCol}>+ колонка</button>
      </header>
      <p className="bd-note">Карточку перетащи мышкой или нажми «→». Колонку можно переставить за заголовок; ✎ — название, ● — цвет.</p>
      {msg && <p className="bd-msg" role="alert">{msg}</p>}
      <div className="bd-cols">
        {cols.map((c) => {
          const items = live.filter((t) => (!t.internal || (openOnly && isOpen(t))) && (t.board ?? "later") === c.id)
            .sort((a, b) => Number(b === target) - Number(a === target) || order(a) - order(b));
          const open = items.filter(isOpen).length;
          const openItems = [...items.filter((t) => t.status === "work" || t.status === "wait"), ...items.filter((t) => t.status === "queue" || t.status === "todo")];
          const card = (t: PlanTask) => <Card key={t.id} t={t} cols={cols} color={colors[`task:${t.id}`]} onColor={(c) => setColor(`task:${t.id}`, c)} onMove={move} onDrop={drop1} onAnswered={reload} onClose={close} onRemove={t.status === "later" ? back : remove1} />;
          return (
            <section key={c.id} className={`bd-col ${dark(c.color) ? "dark" : ""} ${over === c.id ? "over" : ""}`} style={{ background: c.color }}
              onDragOver={(e) => { e.preventDefault(); setOver(c.id); }} onDragLeave={() => setOver(null)} onDrop={(e) => drop(e, c.id)}>
              <header draggable onDragStart={(e) => e.dataTransfer.setData("text/plain", `col:${c.id}`)} title="Перетащи, чтобы переставить колонку">
                <h2>{c.name} <i>{open}</i></h2>
                <span className="bd-tools">
                  <button onClick={() => rename(c)} aria-label="Переименовать">✎</button>
                  <button onClick={() => recolor(c)} aria-label="Сменить цвет">●</button>
                  {items.length === 0 && <button onClick={() => remove(c)} aria-label="Удалить колонку">✕</button>}
                </span>
                {c.sub && <p>{c.sub}</p>}
              </header>
              {/* 17.11: в колонке не больше 7 карточек, остальное за «Ещё N»; «сверху делаю и жду тебя»; отложенное и сделанное — свёрнутый архив */}
              <Limited items={openItems} limit={7} render={card} />
              {(!openOnly || target?.board === c.id && !isOpen(target)) && (["later", "done"] as const).map((s) => {
                const part = items.filter((t) => t.status === s);
                return part.length ? (
                  <details key={s} className="bd-more">
                    <summary>{s === "later" ? "Отложено" : "Архив: сделано"} · {part.length}</summary>
                    <Limited items={part} limit={7} render={card} />
                  </details>
                ) : null;
              })}
            </section>
          );
        })}
      </div>
      {!openOnly && data.tasks.some((t) => t.status === "dropped" && !t.internal) && (
        <details className="bd-internal">
          <summary>Удалённые ({data.tasks.filter((t) => t.status === "dropped" && !t.internal).length})</summary>
          <ul>{data.tasks.filter((t) => t.status === "dropped" && !t.internal).map((t) => <li key={t.id}>{t.title} <button onClick={() => back(t)}>Вернуть</button></li>)}</ul>
        </details>
      )}
      {mine.length > 0 && (
        <details className="bd-internal">
          <summary>Внутреннее Claude — служебные шаги, тебе не нужно разбираться ({mine.length})</summary>
          <ul>{mine.map((t) => <li key={t.id} className={t.status === "done" ? "done" : ""}>{t.title}</li>)}</ul>
        </details>
      )}
    </div>
  );
}
