import { VoiceInput, VoiceTextarea } from "../ui/VoiceField";
// Страница «Нарезка» (architecture/clipper-v0.1.md): моменты длинного YouTube-ролика, которые завод предлагает вырезать в шортсы.
// Она решает по каждому: берём / не берём / позже (+ комментарий); одобренные уходят дежурному кнопкой «Отдать в работу».
import { useEffect, useState } from "react";
import { api, img, type Clip, type ClipNote, type ClipSource, type Work } from "../api";
import { hm, mmss } from "../ui/format";
import { Help, Pencil } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

const VERDICTS = [["take", "Берём"], ["skip", "Не берём"], ["later", "Позже"]] as const;
type Filter = "all" | "none" | "take" | "skip" | "later" | "wip" | "ready";
const FILTERS: [Filter, string][] = [["all", "Все"], ["none", "Без решения"], ["take", "Берём"], ["later", "Позже"], ["skip", "Не берём"], ["wip", "В работе"], ["ready", "Готово"]];
const num = (x: number) => String(x).replace(".", ",");

function Prompt({ label, text }: { label: string; text: string }) {
  return (
    <div>
      <b className="small">{label}</b>
      <textarea readOnly value={text} rows={5} onFocus={(e) => e.currentTarget.select()} />
      <button onClick={() => navigator.clipboard.writeText(text)}>Скопировать</button>
    </div>
  );
}

// Текст, который услышала нейронка: правится слово за словом (таймкоды те же), после сохранения субтитры пересобираются.
function Transcript({ src, n }: { src: string; n: number }) {
  const [words, setWords] = useState<{ t: string; from: number; orig: string }[] | null>(null);
  const [edited, setEdited] = useState(false);
  const [msg, setMsg] = useState<string | null>(null);
  const load = () => api.transcript(src, n).then((d) => { setWords(d.words); setEdited(d.edited); }, (e: Error) => setMsg(e.message));
  const text = words ? words.map((w) => w.t).join(" ") : "";
  const [draft, setDraft] = useState("");
  const save = async () => {
    if (!words) return;
    const parts = draft.split(/\s+/).filter(Boolean);
    if (parts.length !== words.length) { setMsg(`Слов должно остаться ${words.length}, сейчас ${parts.length}: править можно, склеивать и делить нельзя.`); return; }
    try { await api.saveTranscript(src, n, parts); setMsg("Сохранено, субтитры пересобираются…"); await load(); api.renderClip(src, n).catch(() => undefined); }
    catch (e) { setMsg((e as Error).message); }
  };
  return (
    <details className="cl-video" onToggle={(e) => { if (e.currentTarget.open && !words) load().then(() => undefined); }}>
      <summary>✎ Что услышала нейронка{edited ? " (поправлено)" : ""}</summary>
      {words && (
        <div className="cl-edit">
          <VoiceTextarea rows={6} value={draft || text} onValueChange={setDraft} aria-label={`Текст распознавания момента ${n}`} />
          <span className="small muted">Правьте слова на месте, число слов не меняйте. Пустой ход: оригинал остаётся в файле.</span>
          <span className="row"><button onClick={save}>Сохранить и пересобрать субтитры</button>
            {edited && <button onClick={() => { setDraft(words.map((w) => w.orig).join(" ")); }}>Вернуть как услышала</button>}</span>
        </div>
      )}
      {msg && <span className="small" role="status">{msg}</span>}
    </details>
  );
}

// Статус правки (лента правок, notes-ribbon-v0.1): видно, что с каждой правкой стало.
const NOTE_STATUS: Record<ClipNote["status"], string> = { waiting: "ждёт Claude", working: "в работе", applied: "✓ сделано", rejected: "✕ не сделано" };

// «Правки к ролику»: пишет она, уходит в Базу и заказом дежурному — вместо чата.
function Notes({ src, n }: { src: string; n: number }) {
  const [text, setText] = useState("");
  const [d, setD] = useState<{ notes: ClipNote[]; work: Work | null } | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const load = () => api.clipNotes(src, n).then(setD, () => undefined);
  useEffect(() => { load(); }, []); // eslint-disable-line react-hooks/exhaustive-deps
  const send = () => api.addClipNote(src, n, text).then(() => { setText(""); setMsg("Отдано в работу."); load(); }, (e: Error) => setMsg(e.message));
  return (
    <div className="cl-video cl-notes">
      <b className="small">Правки к ролику {n}</b>
      <VoiceTextarea rows={3} value={text} onValueChange={setText} placeholder="Что поправить в этом ролике: субтитры, вставки, склейки, звук…" aria-label={`Правки к ролику ${n}`} />
      <span className="row"><button disabled={!text.trim()} onClick={send}>Отдать в работу</button>
        {d?.work && d.work.stage !== "done" && d.work.stage !== "failed" && <span className="small"><Pencil>{d.work.stage_name}</Pencil></span>}
        {msg && <span className="small" role="status">{msg}</span>}</span>
      {d && d.notes.length > 0 && <ul className="small cl-notelist">{d.notes.slice(0, 5).map((x) => (
        <li key={x.id} className={`note-${x.status}`}><span className="note-badge">{NOTE_STATUS[x.status]}</span> {hm(x.time)}: {x.text}
          {x.what && <div className="muted">{x.status === "applied" ? "Сделано" : "Нет"}{x.version ? ` (${x.version})` : ""}: {x.what}</div>}</li>))}</ul>}
    </div>
  );
}

// Этапы ролика: текст → вставки → сборка. Каждый подтверждает она; следующий открывается после предыдущего.
const STAGES = [["text", "1. Текст верен"], ["inserts", "2. Вставки готовы"], ["build", "3. Сборка принята"]] as const;
function Stages({ c, src, onSaved }: { c: Clip; src: string; onSaved: () => void }) {
  const [err, setErr] = useState<string | null>(null);
  return (
    <div className="cl-video cl-stages" role="group" aria-label={`Этапы ролика ${c.n}`}>
      {STAGES.map(([k, label], i) => {
        const done = c.stages[k];
        const open = i === 0 || c.stages[STAGES[i - 1][0]];
        return <button key={k} aria-pressed={done} disabled={!open && !done}
          onClick={() => api.clipStage(src, c.n, k, !done).then(() => { setErr(null); onSaved(); }, (e: Error) => setErr(e.message))}>
          {done ? "✓ " : ""}{label}</button>;
      })}
      {err && <span className="small status-fail" role="alert">{err}</span>}
    </div>
  );
}

type Phase = "ready" | "wip" | "new" | "problem";
// её ручная отметка важнее; без неё цвет считается по этапам
const phaseOf = (c: Clip): Phase => c.mark ?? (c.stages.build ? "ready" : c.stages.text || c.stages.inserts ? "wip" : "new");
const MARKS: [Phase, string][] = [["new", "Не начат"], ["wip", "В работе"], ["ready", "Готово"], ["problem", "Проблема"]];
function Marks({ c, src, onSaved }: { c: Clip; src: string; onSaved: () => void }) {
  const cur = phaseOf(c);
  return (
    <span className="cl-marks" role="group" aria-label={`Статус ролика ${c.n}`}>
      {MARKS.map(([m, label]) => <button key={m} className={`mk mk-${m}`} aria-pressed={cur === m} title={label} aria-label={label}
        onClick={() => api.clipMark(src, c.n, m).then(onSaved, () => undefined)} />)}
    </span>
  );
}
const FOLD_KEY = "clips-open";  // какие ролики развёрнуты вручную (только удобство, в браузере)
const readOpen = (): Record<string, boolean> => { try { return JSON.parse(localStorage.getItem(FOLD_KEY) ?? "{}"); } catch { return {}; } };

function Row({ c, src, onSaved }: { c: Clip; src: ClipSource; onSaved: () => void }) {
  const [comment, setComment] = useState(c.comment);
  const [err, setErr] = useState<string | null>(null);
  const [style, setStyle] = useState("isle");
  const save = (verdict: string, text = comment) =>
    api.clipDecision(c.id, verdict, text).then(() => { setErr(null); onSaved(); }, (e: Error) => setErr(e.message));
  const link = `${src.url}&t=${c.t_from}s`;
  const phase = phaseOf(c);
  const [open, setOpen] = useState<boolean>(() => readOpen()[c.id] ?? phase !== "ready");  // готовый ролик свёрнут сам
  const toggle = () => { const v = !open; setOpen(v); try { localStorage.setItem(FOLD_KEY, JSON.stringify({ ...readOpen(), [c.id]: v })); } catch { /* без памяти браузера работает */ } };
  const dots = (["text", "inserts", "build"] as const).map((k) => (c.stages[k] ? "●" : "○")).join("");
  if (!open) {
    return (
      <li className={`cl-row cl-fold ${c.verdict ?? "none"} ph-${phase}`}>
        <span className="cl-no">{c.n}</span>
        <span className="cl-hook"><q>{c.hook}</q></span>
        <span className="small">{phase === "ready" ? <b className="status-ok">✓ готов</b> : <span className="muted">{dots}</span>}</span>
        <span className="row">
          <Marks c={c} src={src.id} onSaved={onSaved} />
          {c.final ? <a className="btn" href={c.final} download={`нарезка-${String(c.n).padStart(2, "0")}.mp4`}>⬇ Скачать чистовик</a> : <span className="small muted">чистовика ещё нет</span>}
          <button onClick={toggle} aria-expanded={false}>Развернуть</button>
        </span>
      </li>
    );
  }
  return (
    <li className={`cl-row ${c.verdict ?? "none"} ph-${phase}`}>
      <span className="cl-fold-bar">
        <Marks c={c} src={src.id} onSaved={onSaved} />
        <span className="small muted">этапы {dots}</span>
        {c.final ? <a className="btn" href={c.final} download={`нарезка-${String(c.n).padStart(2, "0")}.mp4`}>⬇ Скачать чистовик</a> : <span className="small muted">чистовика ещё нет</span>}
        <button onClick={toggle} aria-expanded={true}>Свернуть</button>
      </span>
      <span className="cl-no">{c.n}</span>
      <span className="cl-time">
        <a href={link} target="_blank" rel="noreferrer" aria-label={`Открыть ролик на ${mmss(c.t_from)}`}>{mmss(c.t_from)}–{mmss(c.t_to)}</a>
        <span className="small muted">{c.length} с</span>
      </span>
      <span className="cl-hook">
        <q>{c.hook}</q>
        <span className="end">кончается: {c.end}</span>
        {c.thesis && <span className="end"><b>Ключевая мысль:</b> {c.thesis}</span>}
        {c.titles && c.titles.length > 0 && <span className="end"><b>Заголовки:</b> {c.titles.join(" · ")}</span>}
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
        <VoiceInput type="text" value={comment} onDictated={(next) => { if (c.verdict) void save(c.verdict, next); }} disabled={!c.verdict} onValueChange={setComment}
          onBlur={() => c.verdict && comment !== c.comment && save(c.verdict)}
          onKeyDown={(e) => e.key === "Enter" && (e.target as HTMLInputElement).blur()}
          placeholder={c.verdict ? "комментарий" : "сначала решение"} aria-label={`Комментарий к моменту ${c.n}`} />
        {err && <span className="small status-fail" role="alert">{err}</span>}
      </span>
      {c.variants.length > 0 && (
        <details className="cl-video" open>
          <summary>▶ Варианты монтажа ({c.variants.length})</summary>
          <div className="cl-variants">
            {c.variants.map((v) => <figure key={v.url}><video src={v.url} controls preload="none" playsInline /><figcaption>{v.name}</figcaption></figure>)}
          </div>
        </details>
      )}
      {c.inserts.length > 0 && (
        <details className="cl-video">
          <summary>✦ Промпты вставок ({c.inserts.length})</summary>
          <div className="cl-btns" role="group" aria-label="Стиль вставок">
            {Object.entries(c.styles).map(([k, v]) => <button key={k} aria-pressed={style === k} onClick={() => setStyle(k)}>{v.name}</button>)}
          </div>
          <ul className="cl-inserts">
            {c.inserts.map((i) => (
              <li key={i.at}><b>{i.at}</b> «{i.phrase}» <span className="muted">— {i.idea}</span>
                <Prompt label="1. Кадр-картинка (ChatGPT или Kling)" text={`Style: ${c.styles[style]?.look}. ${i.image}`} />
                <Prompt label="2. Движение (Kling 2.5 по этому кадру)" text={`${i.prompt} ${c.styles[style]?.motion}`} />
              </li>
            ))}
          </ul>
        </details>
      )}
      <div className="cl-video cl-upload">
        <label className="btn-upload">⬆ Загрузить вставки к моменту {c.n}
          <input type="file" multiple accept="video/*,image/*" hidden onChange={async (e) => {
            for (const f of Array.from(e.target.files ?? [])) await api.uploadInsert(src.id, c.n, f).catch((x: Error) => setErr(x.message));
            e.target.value = ""; onSaved();
            api.renderClip(src.id, c.n).catch(() => undefined);
          }} />
        </label>
        {c.uploads.length > 0 && <span className="small muted"> загружено: {c.uploads.join(", ")}</span>}
      </div>
      <Stages c={c} src={src.id} onSaved={onSaved} />
      <Transcript src={src.id} n={c.n} />
      <Notes src={src.id} n={c.n} />
      {c.draft && (
        <details className="cl-video">
          <summary>▶ Смотреть нарезку · {c.length} с</summary>
          <video src={c.draft} controls preload="none" playsInline />
        </details>
      )}
      {c.draft && (  /* «и возможность скачать черновые нарезки» (13.11) */
        <a className="btn vm-dl" href={c.draft} download>⬇ Скачать черновик</a>
      )}
    </li>
  );
}

// «Общие правки»: применимы ко всем роликам источника; пишутся в Базу и в правила (rules/clips-general.md).
function GeneralNotes({ src }: { src: string }) {
  const [text, setText] = useState("");
  const [msg, setMsg] = useState<string | null>(null);
  return (
    <section className="card cl-notes">
      <b>Общие правки ко всем нарезкам</b>
      <VoiceTextarea rows={3} value={text} onValueChange={setText} aria-label="Общие правки ко всем нарезкам"
        placeholder="То, что верно для всех роликов: например, «слайд всегда сверху, человек внизу». Станет правилом." />
      <span className="row"><button disabled={!text.trim()} onClick={() => api.addClipNoteAll(src, text).then(() => { setText(""); setMsg("Записано как правило для всех роликов."); }, (e: Error) => setMsg(e.message))}>Записать для всех</button>
        {msg && <span className="small" role="status">{msg}</span>}</span>
    </section>
  );
}

function Source({ src, onSaved }: { src: ClipSource; onSaved: () => void }) {
  const [filter, setFilter] = useState<Filter>("all");
  const [msg, setMsg] = useState<string | null>(null);
  const taken = src.clips.filter((c) => c.verdict === "take").length;
  const pass = (c: Clip, f: Filter) => (f === "all" ? true : f === "none" ? !c.verdict : f === "wip" ? phaseOf(c) === "wip" : f === "ready" ? phaseOf(c) === "ready" : c.verdict === f);
  const count = (f: Filter) => src.clips.filter((c) => pass(c, f)).length;
  const shown = src.clips.filter((c) => pass(c, filter));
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
      <GeneralNotes src={src.id} />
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

const FORMATS: [string, string][] = [["pastor", "Кафедра пастора"], ["podcast", "Подкасты"]];
const DONE_KEY = "clips.done";
const readDone = (): string[] => { try { return JSON.parse(localStorage.getItem(DONE_KEY) ?? "[]"); } catch { return []; } };

// 11.11 вечер (её слова): «если их будет 10, я буду их 10 листать? Нет» — сверху формат, ниже проекты карточками, открыт один;
// прошедшие проекты — «Завершён» (уходят вниз свёрнутыми, вернуть можно).
export default function Clips() {
  const { data, error, reload } = useLoad(api.clips);
  const [fmt, setFmt] = useState(() => { try { return localStorage.getItem("clips.fmt") ?? "pastor"; } catch { return "pastor"; } });
  const [open, setOpen] = useState<string | null>(null);
  const [done, setDone] = useState<string[]>(readDone);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const pickFmt = (f: string) => { setFmt(f); setOpen(null); try { localStorage.setItem("clips.fmt", f); } catch { /* не запомнит */ } };
  const flip = (id: string) => setDone((d) => {
    const next = d.includes(id) ? d.filter((x) => x !== id) : [...d, id];
    try { localStorage.setItem(DONE_KEY, JSON.stringify(next)); } catch { /* не запомнит */ }
    return next;
  });
  const mine = data.sources.filter((s) => (s.format ?? "podcast") === fmt);
  const active = mine.filter((s) => !done.includes(s.id));
  const past = mine.filter((s) => done.includes(s.id));
  const card = (s: ClipSource) => {
    const ok = s.clips.filter((c) => c.verdict === "take").length;
    const ready = s.clips.filter((c) => c.draft).length;
    return (
      <div key={s.id} className={`clip-proj${open === s.id ? " on" : ""}`}>
        <button className="clip-proj-head" onClick={() => setOpen(open === s.id ? null : s.id)} aria-expanded={open === s.id}>
          {s.thumb && <img src={img(s.thumb)} alt="" />}
          <span className="clip-proj-text"><b>{s.title}</b><span className="small muted">{s.channel}</span></span>
          <span className="clip-proj-nums"><span><b>{s.clips.length}</b> моментов</span><span><b>{ok}</b> берём</span><span><b>{ready}</b> готово</span></span>
        </button>
        <button className="small-btn" onClick={() => flip(s.id)}>{done.includes(s.id) ? "Вернуть" : "Завершён"}</button>
      </div>
    );
  };
  const shown = mine.find((s) => s.id === open);
  return (
    <>
      <header className="page-head">
        <div className="title-row"><h1>Нарезки</h1><Help k="clips.page" /></div>
      </header>
      <div className="fmt-tabs">
        {FORMATS.map(([k, label]) => (
          <button key={k} className={fmt === k ? "on" : ""} onClick={() => pickFmt(k)}>
            {label} <span className="muted">{data.sources.filter((s) => (s.format ?? "podcast") === k && !done.includes(s.id)).length}</span>
          </button>
        ))}
      </div>
      {active.length === 0 && <p className="empty-state small muted">Здесь пока нет проектов.</p>}
      <div className="clip-projs">{active.map(card)}</div>
      {shown && <Source key={shown.id} src={shown} onSaved={reload} />}
      {past.length > 0 && (
        <details className="section"><summary className="small muted">Завершённые ({past.length})</summary>
          <div className="clip-projs">{past.map(card)}</div></details>
      )}
    </>
  );
}
