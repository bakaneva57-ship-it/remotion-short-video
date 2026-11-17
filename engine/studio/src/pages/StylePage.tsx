import { VoiceInput, VoiceTextarea } from "../ui/VoiceField";
// Этаж 3 — стиль: шапка (+ «Добавить рефы по ссылкам») и вкладки Обзор, Рефы, Паттерны, Правила, Мои ролики.
import { useEffect, useRef, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import { api, img, type Judges, type Question, SpendNeeded, type Comment, type StyleFull , type Creative } from "../api";
import { Crumbs, Help, Pencil, Strip } from "../ui/marks";
import { StyleName } from "../ui/StyleName";
import { ReadingLanes, readingSummary } from "../ui/Reading";
import { FontPicker } from "../ui/FontPicker";
import { WorkBar } from "../ui/WorkBar";
import { VideoMark } from "../ui/VideoMark";
import { Problem, useLoad } from "../ui/useLoad";
import { CAMERA } from "../ui/format";
import { DownloadList } from "../ui/Downloads";
import { engineLink } from "./Studio";

const STATUS: Record<string, string> = { proven: "проверен", trial: "проба", untested: "не проверен", rejected: "отклонён" };
const TABS = [
  { id: "overview", label: "Обзор" }, { id: "refs", label: "Рефы" }, { id: "patterns", label: "Паттерны" },
  { id: "rules", label: "Правила" }, { id: "videos", label: "Мои ролики" },
] as const;
type Tab = (typeof TABS)[number]["id"];

// Строка для ссылок на ролики автора: каждая ссылка — скачать, привязать к стилю, разобрать. Трата — отдельной кнопкой.
// Загрузки стиля: состояние каждой ссылки, сохраняется между заходами; пока что-то идёт — обновляется каждые 5 с.
function Downloads({ style, tick, retry }: { style: string; tick: number; retry: (url: string) => void }) {
  const { data, reload } = useLoad(() => api.downloads(style), [style, tick]);
  const busy = data?.some((d) => d.state !== "готово" && d.state !== "ошибка");
  useEffect(() => {
    if (!busy) return;
    const t = setInterval(reload, 5000);
    return () => clearInterval(t);
  }, [busy, reload]);
  return <DownloadList items={data ?? []} retry={retry} done="во вкладке «Рефы»" />;
}

function AddRefs({ style, onDone }: { style: string; onDone: () => void }) {
  const [text, setText] = useState("");
  const [tick, setTick] = useState(0);
  const [msg, setMsg] = useState<{ kind: "ok" | "spend" | "error"; text: string } | null>(null);
  const [pending, setPending] = useState<string[] | null>(null);
  const urls = text.split(/\s+/).filter((u) => u.startsWith("http"));
  const send = (approve: boolean, list = pending ?? urls) => {
    setMsg(null);
    setPending(list);
    api.addStyleRefs(style, list, approve).then(
      (r) => { setMsg({ kind: "ok", text: `Поставлено в очередь: ${r.count}. Ход — в списке ниже.` }); setText(""); setPending(null); setTick(tick + 1); onDone(); },
      (e: Error) => setMsg(e instanceof SpendNeeded ? { kind: "spend", text: e.message } : { kind: "error", text: e.message }),
    );
  };
  return (
    <section className="card add-refs">
      <div className="title-row"><h3>Добавить рефы по ссылкам</h3><Help k="style.addrefs" /></div>
      <VoiceTextarea rows={2} value={text} onValueChange={setText}
        placeholder="https://www.instagram.com/reel/…   по одной ссылке в строке" aria-label="Ссылки на ролики автора" />
      <div className="row">
        <button onClick={() => send(false, urls)} disabled={urls.length === 0}>Скачать и разобрать{urls.length > 1 ? ` (${urls.length})` : ""}</button>
        {msg?.kind === "spend" && (
          <>
            <span className="small"><Pencil>Нужно ваше «да»</Pencil> {msg.text}</span>
            <button className="pencil" onClick={() => send(true)}>Да, скачать</button>
            <button onClick={() => { setMsg(null); setPending(null); }}>Отмена</button>
          </>
        )}
        {msg?.kind === "ok" && <span className="small status-ok" role="status">{msg.text}</span>}
        {msg?.kind === "error" && <span className="small status-fail" role="alert">{msg.text}</span>}
      </div>
      <Downloads style={style} tick={tick} retry={(u) => send(false, [u])} />
    </section>
  );
}

function Overview({ d }: { d: StyleFull }) {
  const n = d.numbers;
  const total = Object.values(n.camera).reduce((a, b) => a + b, 0);
  const frames = d.refs.flatMap((r) => r.frames).slice(0, 8);
  return (
    <div className="style-overview">
      <div className="style-main">
        <section className="card">
          <h3>Рецепт</h3>
          {d.recipe.length === 0 ? <p className="muted small">Короткого рецепта нет — смотрите документы ниже.</p> : (
            <dl className="recipe">
              {d.recipe.map((r) => <div key={r.label}><dt>{r.label}</dt><dd>{r.text}</dd></div>)}
            </dl>
          )}
        </section>
        <section className="card">
          <div className="title-row"><h3>Документы стиля</h3><Help k="style.docs" /><span className="muted small">{d.docs.length}</span></div>
          {d.docs.length === 0 ? <p className="muted small">Документы ещё не привязаны к стилю.</p> : d.docs.map((doc) => (
            <details key={doc.doc} className="doc">
              <summary><strong>{doc.topic}</strong> <span className="muted small">{doc.sections.length} разделов</span></summary>
              {doc.sections.map((s) => (
                <details key={s.title} className="doc-section">
                  <summary>{s.title}</summary>
                  <p className="doc-text">{s.text}</p>
                </details>
              ))}
            </details>
          ))}
        </section>
      </div>
      <aside className="style-side">
        <section className="card">
          <div className="title-row"><h3>Кадры</h3><Help k="style.frames" /></div>
          <Strip frames={frames} count={8} emptyText="рефы не разобраны" />
        </section>
        <section className="card">
          <div className="title-row"><h3>Цифры разбора</h3><Help k="style.numbers" /></div>
          {n.refs_analyzed === 0 ? <p className="muted small">Ни один реф ещё не разобран.</p> : (
            <>
              <p className="small">Разобрано рефов: {n.refs_analyzed}. Склеек: {n.shots}. Средний план: {n.avg_shot} с.</p>
              {n.reading && <p className="small">По читалке ({n.refs_read} реф.): {readingSummary(n.reading)} <Help k="style.reading" /></p>}
              <ul className="bars">
                {Object.entries(n.camera).map(([k, v]) => (
                  <li key={k}><span className="small">{CAMERA[k] ?? k}</span>
                    <span className="bar"><span style={{ width: `${(100 * v) / total}%` }} /></span><span className="small muted">{v}</span></li>
                ))}
              </ul>
            </>
          )}
        </section>
      </aside>
    </div>
  );
}

function Refs({ d }: { d: StyleFull }) {
  if (d.refs.length === 0) return <p className="muted small">Рефов пока нет: добавьте ссылки на ролики автора выше.</p>;
  return (
    <div className="refs-list">
      {d.refs.map((r) => (
        <section key={r.id} className="card">
          <div className="card-head">
            <h3>{r.author}</h3>
            <span className="small muted">{r.platform}, склеек {r.shots}</span>
            {r.url && <a className="small" href={r.url} target="_blank" rel="noreferrer">открыть оригинал</a>}
          </div>
          <Strip frames={r.frames} count={40} emptyText="ещё не разобран" />
          {r.reading ? <ReadingLanes r={r.reading} /> : <p className="small muted">Лента читалки ещё не готова: реф в очереди на чтение.</p>}
          {r.creative && <CreativeNote c={r.creative} />}
        </section>
      ))}
    </div>
  );
}

// Креативный помощник (13.11, её просьба): не монтаж, а хук, сценарий, визуал, почему зашло, что взять — розовым блоком
function CreativeNote({ c }: { c: Creative }) {
  const list = (xs: string[] | string) => (Array.isArray(xs) ? <ul>{xs.map((x) => <li key={x}>{x}</li>)}</ul> : <p>{xs}</p>);
  return (
    <div className="creative-note">
      <h4>Креативный помощник</h4>
      {c.summary && <p className="creative-sum">{c.summary}</p>}
      <dl>
        <dt>Хук</dt><dd>{c.hook}</dd>
        <dt>Сценарий</dt><dd>{c.script}</dd>
        <dt>Визуал</dt><dd>{list(c.visual)}</dd>
        <dt>Почему зашло</dt><dd>{list(c.why)}</dd>
        <dt>Что взять нам</dt><dd className="creative-take">{list(c.take)}</dd>
      </dl>
    </div>
  );
}

function Lines({ items, empty }: { items: { key: string; main: string; note?: string }[]; empty: string }) {
  if (items.length === 0) return <p className="muted small">{empty}</p>;
  return <ul className="list card">{items.map((i) => <li key={i.key} className="row"><span>{i.main}</span>{i.note && <span className="small muted">{i.note}</span>}</li>)}</ul>;
}

function Rules({ d }: { d: StyleFull }) {
  return (
    <div className="refs-list">
      <Lines empty="Своих правил у стиля пока нет: они появятся, когда вы утвердите повторяющиеся правки по роликам этого стиля."
        items={d.rules.map((r) => ({ key: r.id, main: r.text }))} />
      <details className="card">
        <summary><strong>Общие правила завода действуют и здесь: {d.factory_rules.length}</strong> <Help k="style.factoryRules" /></summary>
        <ol className="rules-list small">{d.factory_rules.map((r) => <li key={r.id}>{r.text}</li>)}</ol>
      </details>
    </div>
  );
}

const fmt = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

// Судьи (critic-v0.1): Проверяющий (код) + Критик-вкус (агент) → итог; порог 85.
function JudgesLine({ j }: { j: Judges }) {
  const ok = j.total !== null && j.total >= 85;
  return (
    <div className="judges small">
      <span className={ok ? "status-ok" : "status-fail"}>Судьи: {j.total ?? "—"}/100</span>
      <span className="muted"> (Проверяющий {j.checker ?? "—"}, Критик {j.taste ?? "—"}; {j.version}, кругов {j.rounds}) → {j.verdict}</span>
      <Help k="video.judges" />
      {j.notes && <div className="muted">Осталось: {j.notes}</div>}
    </div>
  );
}

// Вопросы Claude по ролику: отвечаете прямо здесь, ответ уходит в Базу и паспорт ролика.
function Questions({ videoId, items, seek, onAnswered }: { videoId: string; items: Question[]; seek: (at: number) => void; onAnswered?: () => void }) {
  const [list, setList] = useState(items);
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [err, setErr] = useState("");
  const send = (q: Question) => {
    const text = (draft[q.id] ?? "").trim();
    if (!text) return;
    api.answer(videoId, q.id, text).then(() => { setList(list.map((x) => (x.id === q.id ? { ...x, answer: text } : x))); setErr(""); onAnswered?.(); },
      (e: Error) => setErr(e.message));
  };
  const open = list.filter((q) => !q.answer).length;
  return (
    <div className="questions">
      <div className="title-row"><span className="small"><strong>Вопросы Claude</strong> {open > 0 && <span className="pencil-text">ждут ответа: {open}</span>}</span><Help k="video.questions" /></div>
      <ol className="small">
        {list.map((q) => (
          <li key={q.id}>
            <span>{q.text}</span>
            {q.at != null && <button className="small-btn seek-btn" onClick={() => seek(q.at as number)} title="Перемотать к этому месту и проиграть кусок">
              ▶ {String(q.at).replace(".", ",")} с</button>}
            {q.answer ? <div className="muted">Ваш ответ: {q.answer}</div> : (
              <div className="row">
                <VoiceInput value={draft[q.id] ?? ""} onValueChange={(v) => setDraft({ ...draft, [q.id]: v })}
                  onKeyDown={(e) => e.key === "Enter" && send(q)} placeholder="Ваш ответ" aria-label={`Ответ: ${q.text}`} />
                <button className="small-btn" onClick={() => send(q)} disabled={!(draft[q.id] ?? "").trim()}>Отправить</button>
              </div>
            )}
          </li>
        ))}
      </ol>
      {err && <span className="small status-fail">{err}</span>}
    </div>
  );
}

// Вид комментария: «•» — ждёт разбора Claude (пользователь пишет одним предложением, Claude раскладывает на «+» и «−»).
const KIND: Record<string, { cls: string; mark: string; label: string }> = {
  like: { cls: "good", mark: "+", label: "хорошо" }, fix: { cls: "fix", mark: "−", label: "исправить" },
  note: { cls: "note", mark: "•", label: "ждёт разбора" },
};

// Мой ролик: видео последней версии и комментарии (что хорошо / что исправить) с секундой из плеера.
function VideoCard({ v }: { v: StyleFull["videos"][number] }) {
  const full = useLoad(() => api.video(v.id), [v.id]);
  const [list, setList] = useState<Comment[]>(v.feedback_list);
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  const player = useRef<HTMLVideoElement>(null);
  const [bump, setBump] = useState(0);
  const more = () => setBump((b) => b + 1);
  const src = full.data?.versions.find((x) => x.url)?.url;
  // перемотка к месту вопроса: кусок с 1,5 с до до 2,5 с после, со звуком (вопрос «что ты говоришь на N с»)
  const seek = (at: number) => {
    const el = player.current;
    if (!el) return;
    const from = Math.max(0, at - 1.5);
    el.currentTime = from;
    el.play().catch(() => {});
    const stop = () => { if (el.currentTime >= at + 2.5) { el.pause(); el.removeEventListener("timeupdate", stop); } };
    el.addEventListener("timeupdate", stop);
  };
  const send = () => {
    const t = player.current && player.current.currentTime > 0 ? fmt(player.current.currentTime) : "";
    api.comment(v.id, text, "note", t).then(() => {
      setList([{ event: String(Date.now()), kind: "note", quote: text, time: new Date().toISOString(), timecode: t || null, done: null }, ...list]);
      setText(""); setErr(""); more();
    }, (e: Error) => setErr(e.message));
  };
  return (
    <article className="card video-card">
      <div className="frame player">
        {src ? <video ref={player} src={src} controls preload="none" playsInline poster={v.cover ? img(v.cover) : undefined} />
          : v.cover ? <img src={img(v.cover)} alt="" /> : <span className="small">{full.data ? "файл ролика ещё не связан" : "…"}</span>}
      </div>
      <div className="video-body">
        <div className="card-head"><h3><Link to={`/video/${encodeURIComponent(v.id)}`}>{v.title}</Link></h3>
          <Link className="small-btn" to={`/video/${encodeURIComponent(v.id)}`}>Открыть разбор</Link><span className="small muted">{v.last_version ?? "без версии"}{v.status ? `, ${v.status}` : ""}</span></div>
        <VideoMark id={v.id} mark={v.mark} file={v.final} title={v.title} />
        {v.about && <p className="small about">«{v.about}…»</p>}
        <WorkBar videoId={v.id} initial={{ work: v.work ?? null, unsent: v.unsent ?? [], claude_alive: v.work?.claude_alive ?? false }}
          bump={bump} onDone={full.reload} />
        {v.judges && <JudgesLine j={v.judges} />}
        <FontPicker videoId={v.id} current={v.font} cover={v.cover} onPicked={more}
          phrase={(v.about || v.title).split(" ").slice(0, 3).join(" ").toLowerCase() || "как дома"} />
        {(v.questions ?? []).length > 0 && <Questions videoId={v.id} items={v.questions ?? []} seek={seek} onAnswered={more} />}
        <div className="title-row"><span className="small muted">Комментарии {list.length}</span><Help k="video.comments" /></div>
        <ul className="comments">
          {list.map((c) => (
            <li key={c.event} className={KIND[c.kind]?.cls ?? "note"}>
              <span className="mark" aria-label={KIND[c.kind]?.label ?? "ждёт разбора"}>{KIND[c.kind]?.mark ?? "•"}</span>
              <span>{c.timecode && <b className="small">{c.timecode} </b>}{c.quote}{c.done && <span className="small muted"> → {c.done}</span>}</span>
            </li>
          ))}
        </ul>
        <VoiceTextarea rows={2} value={text} onValueChange={setText} aria-label={`Комментарий к ролику ${v.title}`}
          placeholder="Одним предложением: что хорошо и что исправить (секунда возьмётся из плеера)"
          onKeyDown={(e) => e.key === "Enter" && (e.metaKey || e.ctrlKey) && text.trim() && send()} />
        <div className="row">
          <button onClick={send} disabled={!text.trim()}>Отправить</button>
          {err && <span className="small status-fail">{err}</span>}
        </div>
      </div>
    </article>
  );
}

export default function StylePage() {
  const { id = "" } = useParams();
  const [params, setParams] = useSearchParams();
  const { data, error, reload } = useLoad(() => api.style(id), [id]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const st = data.style;
  const tab = (params.get("tab") as Tab) ?? "overview";
  const count: Record<Tab, number | null> = {
    overview: null, refs: data.refs.length, patterns: data.patterns.length, rules: data.rules.length, videos: data.videos.length,
  };
  return (
    <>
      <header className="page-head style-head">
        <div>
          <Crumbs path={[{ to: "/studio", label: "Студия" },
            ...(data.engine ? [{ to: engineLink(data.engine.id), label: data.engine.name }] : []), { label: st.name }]} />
          <div className="title-row">
            <StyleName id={st.id} name={st.name} onRenamed={reload}><h1>{st.name}</h1></StyleName><Help k="style.page" />
            {st.params.status && <><span className="badge">{st.params.status}</span><Help k="style.status" /></>}
            <span className="muted small">{st.author}</span>
          </div>
          {st.params.gist && <p>{st.params.gist}</p>}
        </div>
        <AddRefs style={st.id} onDone={reload} />
      </header>

      <div className="tabs" role="tablist" aria-label="Разделы стиля">
        {TABS.map((t) => (
          <span key={t.id} className="tab-wrap">
            <button role="tab" aria-selected={tab === t.id} onClick={() => setParams({ tab: t.id }, { replace: true })}>
              {t.label}{count[t.id] !== null && <span className="muted"> {count[t.id]}</span>}
            </button>
            <Help k={`tab.${t.id}`} />
          </span>
        ))}
      </div>

      <div role="tabpanel">
        {tab === "overview" && <Overview d={data} />}
        {tab === "refs" && <Refs d={data} />}
        {tab === "patterns" && <Lines empty="Паттерны ещё не привязаны к стилю."
          items={data.patterns.map((p) => ({ key: p.id, main: p.name, note: `${STATUS[p.status] ?? p.status}${p.role === "core" ? ", основной" : ""}` }))} />}
        {tab === "rules" && <Rules d={data} />}
        {tab === "videos" && (data.videos.length === 0 ? <p className="muted small">В этом стиле роликов ещё не делали.</p> : (
          <><div className="video-grid">{data.videos.filter((v) => !v.hidden && !!v.file).map((v) => <VideoCard key={v.id} v={v} />)}</div>
          {data.videos.some((v) => v.hidden || !v.file) && <p className="small muted">Убранные и без файла ({data.videos.filter((v) => v.hidden || !v.file).length}) — на странице «Ролики», свёрнуты внизу проекта.</p>}</>
        ))}
      </div>
      <p className="small muted" style={{ marginTop: 12 }}>
        {data.videos.length > 0 && <>Ролики стиля — в проекте <Link to={`/studio/project/${encodeURIComponent(data.videos[0].project)}`}>{data.videos[0].project_name}</Link>.</>}
      </p>
    </>
  );
}
