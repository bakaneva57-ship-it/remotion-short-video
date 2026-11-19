import { VoiceTextarea } from "../ui/VoiceField";
// «Карусели» (17.11): ленты слайдов 1080×1350 из projects/*/carousels/*/png, клик — крупно со стрелками, под каждой поле «Правка» (событие carousel.note в Базу).
import { useEffect, useState } from "react";
import { api, type Carousel, type CarouselPublished } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { FindingsList } from "./Findings";
import { AnswerBox } from "../ui/AnswerBox";
import { Collapse } from "../ui/Collapse";
import { ColorPick, useColors } from "../ui/ColorPick";
import { CarouselEditor } from "./CarouselEditor";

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
  const [draft, setDraft] = useState(false);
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
    <section id={c.id} style={{ scrollMarginTop: 12, margin: "0 0 22px", padding: "16px 14px", background: color || "var(--card, #fff)", border: "1px solid var(--line, #ddd)", borderLeft: "5px solid #e0457b", borderRadius: 10, boxShadow: "0 1px 3px rgba(0,0,0,.06)" }}>
      <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 12, flexWrap: "wrap", marginBottom: 8 }}>
        <h3 style={{ margin: 0, cursor: "pointer" }} onClick={() => setFold(!fold)}>{fold ? "▸" : "▾"} {taken && "✓ "}{c.title} <small className="muted">{c.project} · {n} слайдов{fold && openNotes.length ? ` · правок в работе: ${openNotes.length}` : ""}</small></h3>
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
        {!c.review.allowed && <p className="small" style={{ marginBottom: 0 }}>Исправляю замечания перед показом. Здесь появится проверенная версия. <button className="small-btn" onClick={() => setDraft(!draft)}>{draft ? "Скрыть черновик" : "Показать черновик (ещё не проверен)"}</button></p>}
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
function Talk() {
  const [k, setK] = useState(0);
  return <div style={{ marginBottom: 18 }}>
    <div className="pm-card" style={{ borderLeft: "4px solid #e0457b", padding: "10px 12px" }}>
      <b>💬 Подкинуть идею или историю</b> <span className="muted">— о чём могу рассказать, что понравилось. Можно голосом 🎙. План: 2 карусели в день</span>
      <AnswerBox placeholder="Например: могу рассказать, как переехала во Вьетнам и первый заказ…" onSend={(t) => api.findingIdea(t).then(() => setK(k + 1))} />
    </div>
    <details style={{ marginTop: 8 }}><summary className="muted">Идеи и вопросы Claude (развернуть)</summary><FindingsList key={k} page="carousels" /></details>
  </div>;
}


// 19.11 её слова: «непонятно, какие из них в работе… какие темы на очереди… когда будут сделаны, какие отвеченные, неотвеченные».
type Task = { id: string; title: string; status: string; board?: string; quote?: string };
const stateOf = (c: Carousel, tasks: Task[]): [string, string, string] => {
  const num = c.name.slice(0, 2);
  const her = tasks.find((t) => t.status === "ждёт тебя" && new RegExp(`арусел[а-я]* ${Number(num)}\\b|\\b${num}\\b`).test(t.title));
  const open = c.notes.filter((x) => x.status !== "applied" && x.status !== "rejected");
  if (her) return ["her", "Нужно от тебя", (her.title.split(":").slice(1).join(":").trim() || her.title) + " — смотреть пока нечего, см. список в карусели"];
  if (open.length) return ["work", "В работе", `твоих правок: ${open.length} — ${open.some((x) => !x.status || x.status === "waiting") ? "есть ещё не взятые" : "все взяты"}`];
  if (c.published) return ["posted", "Выложена", ""];
  if (c.review?.allowed === false) return ["work", "В работе", "довожу до допуска Критика"];
  return ["ready", "Готово — смотри", c.review?.taste_score ? `Критик ${c.review.taste_score}` : ""];
};
const GROUPS: [string, string, string][] = [["her", "Нужно от тебя (не смотреть)", "#b3261e"], ["work", "В работе у меня", "#1f6feb"], ["ready", "Готово — смотри", "#1a7f37"], ["posted", "Выложены", "#777"]];
function Summary({ data, tasks }: { data: Carousel[]; tasks: Task[] }) {
  const topics = tasks.filter((t) => !["done", "dropped", "later"].includes(t.status) && (/^Карусель:/.test(t.title) || (t.id.startsWith("t-note") && /карусел/i.test(t.title))));
  return <div className="card" style={{ marginBottom: 12, padding: "10px 12px", display: "grid", gridTemplateColumns: "repeat(auto-fit,minmax(220px,1fr))", gap: 12 }}>
    {GROUPS.map(([key, label, color]) => {
      const list = data.map((c) => [c, stateOf(c, tasks)] as const).filter(([, st]) => st[0] === key);
      return <div key={key}><b style={{ color }}>{label} · {list.length}</b>
        {list.map(([c, st]) => <div key={c.id} className="small"><a href={`#${c.id}`}>{c.title}</a>{st[2] && <span className="muted"> — {st[2]}</span>}</div>)}
        {!list.length && <div className="small muted">пусто</div>}</div>;
    })}
    <div><b>Темы на очереди · {topics.length}</b>{topics.map((t) => <div key={t.id} className="small">{t.title.replace(/^Карусель:\s*/, "")}</div>)}</div>
  </div>;
}

export default function Carousels() {
  const { data, error, reload } = useLoad(api.carousels);
  const { colors, set } = useColors();
  const [tasks, setTasks] = useState<Task[]>([]);
  useEffect(() => { fetch("/api/plan").then((r) => r.ok ? r.json() : null).then((d) => d && setTasks(d.tasks ?? [])).catch(() => {}); }, [data]);
  useEffect(() => { const h = decodeURIComponent(location.hash.slice(1)); if (data && h) document.getElementById(h)?.scrollIntoView(); }, [data]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return <div><Talk /><div className="title-row"><h2>Карусели</h2><button className="small-btn" onClick={reload} title="Перечитать с диска: новые слайды и статусы правок без перезагрузки страницы">Обновить список</button></div><Summary data={data} tasks={tasks} /><details><summary className="muted">Правила каруселей</summary><Heard /></details>{(() => {
    // 19.11 её слова: «непонятно, какие из каруселей я могу открывать… все не прошли техническую проверку, а ты мне их показываешь».
    const ok = (c: Carousel) => !!c.published || c.review?.allowed !== false;
    const one = (c: Carousel) => <One key={c.id} c={c} reload={reload} color={colors[c.id]} onColor={(v) => set(c.id, v)} />;
    const ready = data.filter(ok), wip = data.filter((c) => !ok(c));
    return <>
      <h3 style={{ margin: "14px 0 8px" }}>Можно смотреть · {ready.length}</h3>
      {ready.map(one)}
      {wip.length > 0 && <details style={{ marginTop: 16 }}><summary className="muted"><b>В работе — пока не открывать · {wip.length}</b> (Claude и Codex доделывают; появятся выше, когда пройдут проверку)</summary>{wip.map(one)}</details>}
    </>;
  })()}</div>;
}
