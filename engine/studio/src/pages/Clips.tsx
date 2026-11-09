// Страница «Нарезка» (architecture/clipper-v0.1.md): моменты длинного YouTube-ролика, которые завод предлагает вырезать в шортсы.
// Она решает по каждому: берём / не берём / позже (+ комментарий); одобренные уходят дежурному кнопкой «Отдать в работу».
import { useState } from "react";
import { api, img, type Clip, type ClipSource } from "../api";
import { hm, mmss } from "../ui/format";
import { Help, Pencil } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

const VERDICTS = [["take", "Берём"], ["skip", "Не берём"], ["later", "Позже"]] as const;
type Filter = "all" | "none" | "take" | "skip" | "later";
const FILTERS: [Filter, string][] = [["all", "Все"], ["none", "Без решения"], ["take", "Берём"], ["later", "Позже"], ["skip", "Не берём"]];
const num = (x: number) => String(x).replace(".", ",");

function Row({ c, src, onSaved }: { c: Clip; src: ClipSource; onSaved: () => void }) {
  const [comment, setComment] = useState(c.comment);
  const [err, setErr] = useState<string | null>(null);
  const save = (verdict: string, text = comment) =>
    api.clipDecision(c.id, verdict, text).then(() => { setErr(null); onSaved(); }, (e: Error) => setErr(e.message));
  const link = `${src.url}&t=${c.t_from}s`;
  return (
    <li className={`cl-row ${c.verdict ?? "none"}`}>
      <span className="cl-no">{c.n}</span>
      <span className="cl-time">
        <a href={link} target="_blank" rel="noreferrer" aria-label={`Открыть ролик на ${mmss(c.t_from)}`}>{mmss(c.t_from)}–{mmss(c.t_to)}</a>
        <span className="small muted">{c.length} с</span>
      </span>
      <span className="cl-hook">
        <q>{c.hook}</q>
        <span className="end">кончается: {c.end}</span>
      </span>
      <span className="cl-score" title="Х хук, З закрытость, У универсальность, Э эмоция, С спорность">
        <span className="cl-total">{num(c.total)}</span>
        <span className="cl-parts">{Object.entries(c.scores).map(([k, v]) => <span key={k}><i>{k}</i> {v}</span>)}</span>
      </span>
      <span className="cl-quote">
        {c.has_quote ? <span className="status-ok">её цитата: {c.quote.replace(/^да:\s*/i, "")}</span> : <span className="muted">{c.quote || "нет"}</span>}
        {c.risk && <span className="cl-risk">риск: {c.risk}</span>}
      </span>
      <span className="cl-decide">
        <span className="cl-btns" role="group" aria-label={`Решение по моменту ${c.n}`}>
          {VERDICTS.map(([v, label]) => (
            <button key={v} className={v} aria-pressed={c.verdict === v} onClick={() => save(v)}>{label}</button>
          ))}
        </span>
        <input type="text" value={comment} disabled={!c.verdict} onChange={(e) => setComment(e.target.value)}
          onBlur={() => c.verdict && comment !== c.comment && save(c.verdict)}
          onKeyDown={(e) => e.key === "Enter" && (e.target as HTMLInputElement).blur()}
          placeholder={c.verdict ? "комментарий" : "сначала решение"} aria-label={`Комментарий к моменту ${c.n}`} />
        {err && <span className="small status-fail" role="alert">{err}</span>}
      </span>
    </li>
  );
}

function Source({ src, onSaved }: { src: ClipSource; onSaved: () => void }) {
  const [filter, setFilter] = useState<Filter>("all");
  const [msg, setMsg] = useState<string | null>(null);
  const taken = src.clips.filter((c) => c.verdict === "take").length;
  const count = (f: Filter) => src.clips.filter((c) => (f === "all" ? true : f === "none" ? !c.verdict : c.verdict === f)).length;
  const shown = src.clips.filter((c) => (filter === "all" ? true : filter === "none" ? !c.verdict : c.verdict === filter));
  const w = src.work;
  const busy = w && w.stage !== "done" && w.stage !== "failed";
  return (
    <>
      <section className="card cl-src">
        <a className="yt-thumb" href={src.url} target="_blank" rel="noreferrer" aria-label={`Открыть на YouTube: ${src.title}`}>
          {src.thumb ? <img src={img(src.thumb)} alt="" /> : <span className="small">нет обложки</span>}
          <span className="yt-len">{mmss(src.duration)}</span>
        </a>
        <div className="cl-src-body">
          <a className="yt-title" href={src.url} target="_blank" rel="noreferrer">{src.title}</a>
          <span className="small muted">{src.channel}, {Math.round(src.duration / 60)} мин, предложено моментов: {src.clips.length}</span>
          <span className="small muted">Таймкоды ±10 с — уточним по одобренным.</span>
        </div>
        <div className="cl-side">
          <span className="cl-count">{taken > 0 ? <Pencil>одобрено {taken}</Pencil> : "одобрено 0"}</span>
          {busy ? (
            <span className="small"><Pencil>{w.stage_name}</Pencil>{w.eta ? `, готово примерно к ${hm(w.eta)}` : ""}.
              {!w.claude_alive && " Claude сейчас не на связи: заказ возьмёт, когда откроется чат."}</span>
          ) : (
            <span className="row">
              <button disabled={taken === 0}
                onClick={() => { setMsg(null); api.clipsWork(src.id).then(onSaved, (e: Error) => setMsg(e.message)); }}>
                Отдать в работу{taken ? ` (${taken})` : ""}</button>
              <Help k="clips.work" />
            </span>
          )}
          {w?.stage === "done" && !busy && <span className="small muted">прошлый заказ готов {hm(w.updated ?? w.requested)}</span>}
          {msg && <span className="small status-fail" role="alert">{msg}</span>}
        </div>
      </section>
      <div className="cl-tools">
        <div className="chips" role="group" aria-label="Фильтр по решению">
          {FILTERS.map(([f, label]) => (
            <button key={f} aria-pressed={filter === f} onClick={() => setFilter(f)}>{label} <span className="muted">{count(f)}</span></button>
          ))}
        </div>
      </div>
      <div className="cl-head" aria-hidden="true">
        <span>№</span>
        <span>время <Help k="clips.time" /></span>
        <span>хук и конец <Help k="clips.hook" /></span>
        <span>итог <Help k="clips.scores" /></span>
        <span>её цитата, риск <Help k="clips.quote" /></span>
        <span>решение <Help k="clips.decide" /></span>
      </div>
      {shown.length === 0 ? <p className="empty-state small muted">В этом фильтре моментов нет.</p>
        : <ul className="cl-list">{shown.map((c) => <Row key={c.id + (c.decided ?? "")} c={c} src={src} onSaved={onSaved} />)}</ul>}
    </>
  );
}

export default function Clips() {
  const { data, error, reload } = useLoad(api.clips);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <div className="title-row"><h1>Нарезка</h1><Help k="clips.page" /></div>
        <p className="wide">Моменты из длинных роликов YouTube, которые стоит вырезать в шортсы. По каждому решите: берём, не берём или позже.</p>
      </header>
      {data.sources.length === 0
        ? <p className="empty-state small muted">Моментов пока нет. Завод предложит их, когда разберёт длинный ролик из вкладки YouTube.</p>
        : data.sources.map((s) => <Source key={s.id} src={s} onSaved={reload} />)}
    </>
  );
}
