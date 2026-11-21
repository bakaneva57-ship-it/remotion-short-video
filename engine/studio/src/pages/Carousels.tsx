import { VoiceTextarea } from "../ui/VoiceField";
// «Карусели» (17.11): ленты слайдов 1080×1350 из projects/*/carousels/*/png, клик — крупно со стрелками, под каждой поле «Правка» (событие carousel.note в Базу).
import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import PhotoPick from "./PhotoPick";
import { Questions } from "./VideoReview";
import { WaitingMark } from "../ui/ReplyStatus";
import { api, type Carousel, type CarouselPublished, type PlanTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { FindingsList } from "./Findings";
import { AnswerBox } from "../ui/AnswerBox";
import { Collapse } from "../ui/Collapse";
import { ColorPick, useColors } from "../ui/ColorPick";
import { CarouselEditor } from "./CarouselEditor";
import "./carousels.css";

// 18.11 её просьба: скачанные карусели сворачиваются в одну строку (запоминается в этом браузере).
const foldKey = (c: Carousel) => `carousel-fold:${c.id}`;
const getFold = (c: Carousel) => { try { return localStorage.getItem(foldKey(c)) === "1"; } catch { return false; } };
const putFold = (c: Carousel, v: boolean) => { try { localStorage.setItem(foldKey(c), v ? "1" : "0"); } catch { /* без памяти */ } };
const STATUS: Record<string, [string, string]> = { waiting: ["ждёт исполнителя", "#b26a00"], working: ["в работе", "#1f6feb"], applied: ["сделано", "#1a7f37"], rejected: ["не делаем", "#777"] };

// 19.11 её просьба: «в самом этом правила написать, чтобы я понимала, что ты их услышал… вверху».
function Heard() {
  const [text, setText] = useState("");
  useEffect(() => { fetch("/api/doc?path=knowledge/formats/carousels/HEARD.md").then((r) => r.ok ? r.json() : null).then((d) => d && setText(d.text)).catch(() => {}); }, []);
  if (!text) return null;
  const lines = text.split("\n").filter((l) => l.trim() && !l.startsWith("# "));
  return <details open className="card" style={{ marginBottom: 12, padding: "8px 12px" }}>
    <summary><b>Правила каруселей: что я услышал из твоих правок</b></summary>
    {lines.map((l, i) => l.startsWith("## ") ? <h4 key={i} style={{ margin: "8px 0 2px" }}>{l.slice(3)}</h4>
      : <div key={i} style={{ fontSize: 13, lineHeight: 1.4 }}>{l.replace(/\*\*/g, "").replace(/`/g, "")}</div>)}
  </details>;
}

const src = (c: Carousel, f: string) => `/api/carousels/${c.project}/${c.name}/png/${f}?v=${c.review?.revision ?? "legacy"}`;

function One({ c, reload, color, onColor }: { c: Carousel; reload: () => void; color?: string; onColor: (v: string) => void }) {
  const [big, setBig] = useState<number | null>(null);
  const [edit, setEdit] = useState<number | null>(null);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [fold, setFoldState] = useState(() => getFold(c));
  const [showDone, setShowDone] = useState(false);
  const [draft, setDraft] = useState(true);
  const [taking, setTaking] = useState(false);
  const [taken, setTaken] = useState(() => { try { return localStorage.getItem(`carousel-taken:${c.id}`) === "1"; } catch { return false; } });
  const setFold = (v: boolean) => { setFoldState(v); putFold(c, v); };
  const n = c.slides.length;
  const openNotes = c.notes.filter((x) => x.status !== "applied" && x.status !== "rejected");
  const doneNotes = c.notes.filter((x) => x.status === "applied" || x.status === "rejected");
  useEffect(() => {
    if (big === null) return;
    const k = (e: KeyboardEvent) => {
      if (e.key === "ArrowRight") setBig((b) => (b === null ? b : Math.min(n - 1, b + 1)));
      else if (e.key === "ArrowLeft") setBig((b) => (b === null ? b : Math.max(0, b - 1)));
      else if (e.key === "Escape") setBig(null);
    };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [big, n]);
  const save = () => {
    setBusy(true);
    api.carouselNote(c.project, c.name, text).then(() => { setText(""); reload(); }, (e: Error) => alert(`Не сохранилось: ${e.message}`)).finally(() => setBusy(false));
  };
  return (
    <section id="carousel-detail" style={{ scrollMarginTop: 12, margin: "0 0 22px", padding: "16px 14px", background: color || "var(--card, #fff)", border: "1px solid var(--line, #ddd)", borderLeft: "5px solid #e0457b", borderRadius: 10, boxShadow: "0 1px 3px rgba(0,0,0,.06)" }}>
      <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 12, flexWrap: "wrap", marginBottom: 8 }}>
        <h3 style={{ margin: 0, cursor: "pointer" }} onClick={() => setFold(!fold)}>{fold ? "▸" : "▾"} {taken && "✓ "}{c.title} <small className="muted">{n} слайдов{fold && openNotes.length ? ` · правок в работе: ${openNotes.length}` : ""}</small></h3>
        <span style={{ display: "flex", gap: 8, alignItems: "center" }}>
        {(c.manual_edits ?? 0) > 0 && <span className="small" style={{ color: "#b26a00", fontWeight: 600 }} title="Текст правился руками в Студии: допуск Критика снят до новой проверки">правлено вручную · {c.manual_edits}</span>}
                {c.review?.allowed && !c.published && (taken
          ? <span className="small" style={{ color: "#1a7f37", fontWeight: 600 }} title="Убрана из «Мне», больше не напомню">✓ Взяла</span>
          : <button className="small-btn" disabled={taking} title="Уберу её из «Мне» и сверну: больше не напомню"
              onClick={() => { setTaking(true); api.meSeen(`${c.id}@${(c.review?.revision ?? "").slice(0, 12)}`)
                .then(() => { try { localStorage.setItem(`carousel-taken:${c.id}`, "1"); } catch { /* без памяти */ } setTaken(true); setFold(true); },
                      (e: Error) => alert(`Не отметилось: ${e.message}`)).finally(() => setTaking(false)); }}>{taking ? "Отмечаю…" : "Взяла / выложила"}</button>)}
        <ColorPick value={color} onPick={onColor} />
        <button className="small-btn" onClick={() => setFold(!fold)}>{fold ? "Развернуть" : "Свернуть"}</button>
        {c.review?.allowed !== false && <a className="small-btn" href={`/api/carousels/${encodeURIComponent(c.project)}/${encodeURIComponent(c.name)}/download`} download
          style={{ display: "inline-block", whiteSpace: "nowrap", textDecoration: "none", padding: "7px 12px", border: "1px solid var(--line)", borderRadius: 6, background: "#fff", color: "var(--ink)", fontWeight: 500 }} onClick={() => setTimeout(() => setFold(true), 300)}>Скачать все слайды (ZIP)</a>}
        </span>
      </div>
      {c.published && <Stats p={c.published} />}
      {!!c.questions?.length && <Questions videoId={c.id} items={c.questions} onAnswered={reload} />}
      {!fold && <>
      {!c.published && c.review?.allowed !== false && <PublishLink c={c} reload={reload} />}
      {c.origin && <p className="small muted" style={{ margin: "0 0 10px" }}>
        <a href={c.origin.permalink} target="_blank" rel="noreferrer">Исходный рилс ↗</a>
        {c.origin.views != null && <> · {c.origin.views.toLocaleString("ru")} просмотров на {new Date(c.origin.measured).toLocaleDateString("ru", { day: "numeric", month: "short" })}</>}
        {c.origin.trial_status === "unknown" && <> · статус «пробный» не подтверждён</>}
      </p>}
      {c.review?.required && <div className="pm-card" style={{ marginBottom: 10, padding: "10px 12px" }}>
        <b>{c.review.verdict}</b>
        <span> · Техническая проверка: {c.review.technical_passed ? "пройдена" : "в работе"}</span>
        {c.review.allowed && <details style={{ marginTop: 6 }}><summary>Что проверил Критик · {c.review.taste_score}/100</summary>
          <p className="small muted">Редакторская оценка понятности, речи и оформления. Охваты не прогнозирует.</p>
          {Object.entries(c.review.criteria ?? {}).map(([key, value]) => <p className="small" key={key}>{value.reason} · {value.score}/100</p>)}
        </details>}
        {!c.review.allowed && !!c.review.blockers?.length && <ul className="small">
          {c.review.blockers.map((blocker, index) => <li key={index}>{blocker}</li>)}
        </ul>}
        {!c.review.allowed && <p className="small" style={{ marginBottom: 0 }}>Критик ещё не смотрел — слайды ниже черновые. <button className="small-btn" onClick={() => setDraft(!draft)}>{draft ? "Скрыть черновик" : "Показать черновик (ещё не проверен)"}</button></p>}
      </div>}
      {(c.review?.allowed !== false || draft) && <div style={{ display: "flex", gap: 8, overflowX: "auto", paddingBottom: 6 }}>
        {c.slides.map((f, i) => (
          <div key={f} style={{ position: "relative", flex: "none" }}>
            <img src={src(c, f)} alt={`Слайд ${i + 1}`} loading="lazy" onClick={() => setBig(i)}
              style={{ height: 300, aspectRatio: "1080 / 1350", width: 240, objectFit: "cover", borderRadius: 6, cursor: "zoom-in", display: "block" }} />
            <button className="small-btn" onClick={() => setEdit(i)} title={`Править текст слайда ${i + 1}`}
              style={{ position: "absolute", right: 6, bottom: 6, background: "#fff", boxShadow: "0 1px 4px #0004" }}>✎ {i + 1}</button>
          </div>
        ))}
      </div>}
      <div style={{ display: "flex", gap: 8, marginTop: 6, alignItems: "flex-start" }}>
        <VoiceTextarea value={text} rows={2} placeholder="Правка к карусели: что поменять (номер слайда и суть)" onValueChange={setText} style={{ flex: 1 }} />
        <button disabled={busy || !text.trim()} onClick={save}>Сохранить правку</button>
      </div>
      {openNotes.map((x) => <Note key={x.id} x={x} />)}
      {doneNotes.length > 0 && <button type="button" className="kit-link" onClick={() => setShowDone(!showDone)}>{showDone ? "скрыть сделанные правки" : `сделанные правки: ${doneNotes.length}`}</button>}
      {showDone && doneNotes.map((x) => <Note key={x.id} x={x} />)}
      {(c.versions?.length ?? 0) > 0 && <details style={{ marginTop: 8 }}><summary className="muted">Прошлые версии ({c.versions!.length})</summary>
        {c.versions!.map((v) => <div key={v.dir} style={{ marginTop: 8 }}>
          <div className="small muted">{new Date(v.time * 1000).toLocaleString("ru", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })} · {v.slides.length} слайдов</div>
          <div style={{ display: "flex", gap: 6, overflowX: "auto" }}>{v.slides.map((f) => <img key={f} loading="lazy" src={`/api/carousels/${c.project}/${c.name}/old/${v.dir}/${f}`} alt="" style={{ height: 150, width: 120, objectFit: "cover", borderRadius: 4, flex: "none" }} />)}</div>
        </div>)}
      </details>}
      </>}
      {edit !== null && <CarouselEditor c={c} start={edit} onClose={() => setEdit(null)} onSaved={reload} />}
      {big !== null && (
        <div onClick={() => setBig(null)} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,.85)", zIndex: 50, display: "flex", alignItems: "center", justifyContent: "center", gap: 16 }}>
          <button onClick={(e) => { e.stopPropagation(); setBig(Math.max(0, big - 1)); }}>←</button>
          <img src={src(c, c.slides[big])} alt={`Слайд ${big + 1}`} onClick={(e) => e.stopPropagation()} style={{ maxHeight: "94vh", maxWidth: "80vw" }} />
          <button onClick={(e) => { e.stopPropagation(); setBig(Math.min(n - 1, big + 1)); }}>→</button>
          <span style={{ position: "absolute", bottom: 10, color: "#fff" }}>{big + 1} / {n} <button className="small-btn" onClick={(e) => { e.stopPropagation(); setEdit(big); setBig(null); }}>✎ Править этот слайд</button></span>
        </div>
      )}
    </section>
  );
}

// Выложенная карусель: замеры 1-й, 3-й, 7-й день (её решение 18.11). Служба tools/carousel_stats.py делает их сама.
const METRICS: [string, string][] = [["views", "Просмотры"], ["reach", "Охват"], ["likes", "Лайки"], ["comments", "Комм."], ["saved", "Сохр."], ["shares", "Репосты"]];
function Stats({ p }: { p: CarouselPublished }) {
  const posted = new Date(p.posted);
  const next = [1, 3, 7].find((d) => !p.measures.some((m) => m.day === d));
  const fmt = (d: Date) => d.toLocaleString("ru", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
  return <div className="pm-card" style={{ marginBottom: 10, padding: "10px 12px" }}>
    <b>Выложена</b> <span className="muted">{fmt(posted)} · <a href={p.permalink} target="_blank" rel="noreferrer">пост ↗</a> · @{p.account}</span>
    <table style={{ marginTop: 6, fontSize: 14, borderCollapse: "collapse" }}>
      <thead><tr><th style={{ textAlign: "left", paddingRight: 14 }}>Замер</th>{METRICS.map(([, t]) => <th key={t} style={{ paddingRight: 14 }}>{t}</th>)}</tr></thead>
      <tbody>{p.measures.map((m) => <tr key={m.time}><td style={{ paddingRight: 14 }}>{m.label}</td>{METRICS.map(([k]) => <td key={k} style={{ textAlign: "center", paddingRight: 14 }}>{m.metrics[k] ?? "—"}</td>)}</tr>)}</tbody>
    </table>
    {next && <p className="small muted" style={{ margin: "6px 0 0" }}>Следующий замер — {next}-й день, {fmt(new Date(posted.getTime() + next * 86400000))}, сам.</p>}
  </div>;
}

function PublishLink({ c, reload }: { c: Carousel; reload: () => void }) {
  const [url, setUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const go = () => { setBusy(true); api.carouselPublish(c.project, c.name, url.trim()).then(() => { setUrl(""); reload(); }, (e: Error) => alert(`Не связалось: ${e.message}`)).finally(() => setBusy(false)); };
  return <div style={{ display: "flex", gap: 8, margin: "0 0 8px" }}>
    <input value={url} onChange={(e) => setUrl(e.target.value)} placeholder="Выложила? Вставь ссылку на пост — буду снимать цифры 1-й, 3-й, 7-й день" style={{ flex: 1 }} />
    <button disabled={busy || !url.includes("instagram.com/")} onClick={go}>Выложила</button>
  </div>;
}

// Правка с ходом работы: ждёт → в работе → сделано (что именно). Длинный текст свёрнут до 2 строк.
function Note({ x }: { x: Carousel["notes"][number] }) {
  const [label, color] = STATUS[x.status ?? "waiting"] ?? STATUS.waiting;
  return <div style={{ margin: "6px 0 0", fontSize: 14 }}>
    <span style={{ color, fontWeight: 600 }}>● {x.status === "applied" || x.status === "rejected" ? "отвечено" : "не отвечено"} · {label}{x.who && x.status !== "waiting" ? ` · ${x.who}` : ""}</span> <span className="muted">{x.time.slice(5, 16).replace("T", " ")}</span>
    {x.what && <span className="muted"> · {x.what}</span>}
    <Collapse lines={2}><span className="muted">{x.text}</span></Collapse>
  </div>;
}

// 18.11 её слова: «разговоры про карусели перенесла в карусели… плашка, что я могу подкидывать идеи… вопросы от Клода…
// план — 2 карусели в день». Сверху плашка-идея, ниже идеи и вопросы-интервью, ещё ниже готовые карусели.
function Talk({ count }: { count: number }) {
  const [k, setK] = useState(0);
  return <details className="carousel-fold" open={location.hash.startsWith("#finding-") || undefined}>
    <summary>Идеи и вопросы Claude {count > 0 && <WaitingMark count={count} />}</summary>
    <AnswerBox placeholder="Подкинуть идею или историю" onSend={(text) => api.findingIdea(text).then(() => setK(k + 1))} />
    <FindingsList key={k} page="carousels" />
  </details>;
}

const LABELS = { ready: "Готово смотреть", her: "Ждёт тебя", work: "В работе", posted: "Выложена" };
const waitingTask = (c: Carousel, tasks: PlanTask[]) => {
  const number = Number(c.name.split("-")[0]);
  return tasks.find((t) => t.status === "wait" && new RegExp(`карусел[а-я]*\\s+0?${number}\\b`, "i").test(t.title));
};
function stateOf(c: Carousel, tasks: PlanTask[]): keyof typeof LABELS {
  if (c.questions?.some((q) => q.answer == null) || waitingTask(c, tasks)) return "her";
  if (c.published) return "posted";
  if (c.editorial_decision === "taken_in_work" || c.review?.allowed !== true
      || c.notes.some((n) => n.status !== "applied" && n.status !== "rejected")) return "work";
  return "ready";
}

export default function Carousels() {
  const { data, error, reload } = useLoad(api.carousels);
  const { data: plan, reload: reloadPlan } = useLoad(api.plan);
  const { data: findings, reload: reloadFindings } = useLoad(api.findings);
  const { colors, set } = useColors();
  const { hash } = useLocation();
  const selected = data?.find((c) => `#${c.id}` === hash);
  useEffect(() => {
    const refresh = () => { reloadPlan(); reloadFindings(); };
    window.addEventListener("me-changed", refresh);
    return () => window.removeEventListener("me-changed", refresh);
  }, [reloadPlan, reloadFindings]);
  useEffect(() => {
    if (selected) document.getElementById("carousel-detail")?.scrollIntoView({ block: "start" });
  }, [selected?.id]);
  const tasks = plan?.tasks ?? [];
  const topics = tasks.filter((t) => ["queue", "work"].includes(t.status) && /^Карусель:/.test(t.title));
  const waitCount = findings?.items.filter((f) => f.page === "carousels" && f.waiting_for_answer).length ?? 0;
  return <div>
    <header className="page-head title-row"><h1>Карусели</h1><button className="small-btn" onClick={reload}>Обновить список</button></header>
    <div className="carousel-tools">
      <PhotoPick />
      <Talk count={waitCount} />
      <details className="carousel-fold"><summary>Правила каруселей</summary><Heard /></details>
    </div>
    {error && <Problem error={error} />}
    {!error && !data && <p className="muted">Загружаю…</p>}
    {selected && <>
      <div className="carousel-detail-top"><Link to="/carousels#carousel-list">К списку</Link>
        {waitingTask(selected, tasks) && <Link to={`/board#${waitingTask(selected, tasks)!.id}`}><WaitingMark text="Ответить на вопрос" /></Link>}
      </div>
      <One key={selected.id} c={selected} reload={reload} color={colors[selected.id]} onColor={(value) => set(selected.id, value)} />
    </>}
    <div className="carousel-index" id="carousel-list">
      {data?.map((c) => ({ c, state: stateOf(c, tasks) }))
        .sort((a, b) => Object.keys(LABELS).indexOf(a.state) - Object.keys(LABELS).indexOf(b.state))
        .map(({ c, state }) => <article className="carousel-entry" key={c.id} style={{ background: colors[c.id] }}>
          <Link className="carousel-tile" to={`#${c.id}`}>
            <img src={src(c, c.slides[0])} loading="lazy" alt="" width={56} height={70} />
            <div><b>{c.title}</b><span className={`reply-badge carousel-${state}`}>{LABELS[state]}</span></div>
          </Link>
          <ColorPick value={colors[c.id]} onPick={(value) => set(c.id, value)} />
        </article>)}
    </div>
    {topics.length > 0 && <details className="carousel-fold"><summary>Темы на очереди · {topics.length}</summary>
      <ul>{topics.map((t) => <li key={t.id}><Link to={`/board#${t.id}`}>{t.title.replace(/^Карусель:\s*/, "")}</Link></li>)}</ul>
    </details>}
  </div>;
}
