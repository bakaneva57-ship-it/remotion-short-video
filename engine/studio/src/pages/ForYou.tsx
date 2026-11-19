import { VoiceInput } from "../ui/VoiceField";
// «Мне»: всё, где нужно её решение (решение 11.11, rules/studio-ui.md п. 21, 32, 36). Пусто — от неё ничего не нужно.
// «Посмотрела» гасит пункт (Базу не трогает), «Вернуть» — если нажала по ошибке. Названия роликов человеческие, вопрос целиком.
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, type MeTask } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const GROUPS: [string, string][] = [["inserts", "Согласовать вставки до монтажа"], ["watch", "Оценить черновик"], ["answer", "Ответить на вопрос"], ["place", "Куда отнести файл"]];

function QueueTime({ value }: { value: string }) {
  return <time className="muted" dateTime={value.replace(" ", "T")} title={value.replace("T", " ")}>{value.slice(8, 10)}.{value.slice(5, 7)} {value.slice(11, 16)}</time>;
}

function CodexQueueStatus() {
  const { data, error, reload } = useLoad(api.codexQueue);
  useEffect(() => {
    const timer = window.setInterval(reload, 30_000);
    return () => window.clearInterval(timer);
  }, [reload]);

  return (
    <section className="me-codex small" aria-label="Codex сейчас">
      <strong>Codex сейчас</strong>
      {error ? <span className="muted">Очередь недоступна</span> : !data ? <span className="muted">Загружаю очередь…</span> : (
        <>
          {data.running.length ? data.running.map(({ name, started }) => (
            <span key={name}>В работе {name}{started && <> с <QueueTime value={started} /></>}</span>
          )) : <span>Нет активного задания</span>}
          <span>В очереди {data.queued}</span>
          {data.recent.length > 0 && (
            <ul aria-label="Последние завершённые задания">
              {data.recent.map(({ name, status, finished }) => (
                <li key={name}>{status === "done" ? "Готово" : "Ошибка"} {name} <QueueTime value={finished} /></li>
              ))}
            </ul>
          )}
        </>
      )}
    </section>
  );
}

export default function ForYou() {
  const { data, error, reload } = useLoad(api.me);
  const vids = useLoad(api.videos);
  // 19.11 её вопрос «почему в "Мне" не отображается»: допущенные карусели — в «Оценить черновик»; «Посмотрела» помнит ревизию в браузере.
  const cars = useLoad(api.carousels);
  const [carSeen, setCarSeen] = useState<Record<string, boolean>>(() => { try { return JSON.parse(localStorage.getItem("me-carousels-seen") || "{}"); } catch { return {}; } });
  const seeCar = (k: string) => { const n = { ...carSeen, [k]: true }; setCarSeen(n); try { localStorage.setItem("me-carousels-seen", JSON.stringify(n)); } catch { /* без памяти */ } };
  const carRows = (cars.data ?? []).filter((c) => c.review?.allowed && !c.published).map((c) => ({ c, k: `${c.id}@${c.review?.revision ?? ""}` })).filter((x) => !carSeen[x.k]);
  const [pick, setPick] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState("");
  const [own, setOwn] = useState<Record<string, string>>({});
  const [said, setSaid] = useState<Record<string, string>>({});
  const heading = (
    <>
      <header className="page-head">
        <h1>Мне</h1>
        <p>Всё, где нужно ваше решение. Посмотрели — нажмите «Посмотрела», пункт уйдёт вниз в «Уже решено».</p>
      </header>
      <CodexQueueStatus />
    </>
  );
  if (error) return <>{heading}<Problem error={error} /></>;
  if (!data) return <>{heading}<p className="muted">Загружаю…</p></>;
  const act = (key: string, f: () => Promise<unknown>) => { setBusy(key); f().then(() => { reload(); window.dispatchEvent(new Event("me-changed")); }).finally(() => setBusy("")); };
  // 12.11 её «нажимаю Ответить — ничего не происходит»: ✓ «ответ записан» видно 2,5 с, потом пункт уходит
  const answer = (t: MeTask, text: string, pick?: number) => {
    setBusy(t.key);
    api.answer(t.subject!, t.key, text, pick)
      .then((r) => { setSaid((m) => ({ ...m, [t.key]: `ответ записан: «${text || "вариант"}» — ${r.message ?? "в работе"}` })); setTimeout(() => { reload(); window.dispatchEvent(new Event("me-changed")); }, 2500); })
      .catch((e) => setSaid((m) => ({ ...m, [t.key]: `не сохранилось: ${e}` })))
      .finally(() => setBusy(""));
  };
  const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  // Вопрос конкретно (п. 36): ролик, кадр на нужной секунде, «▶ кусок», ответ кнопкой или своими словами — и сразу в работу (п. 39)
  const ask = (t: MeTask) => (
    <li key={t.key} className="me-row me-ask">
      <div className="me-text">
        {t.at != null && <span className="muted small">{mmss(t.at)} · </span>}
        <p className="me-q">{t.title}</p>
        {said[t.key] ? <p className="small">✓ {said[t.key]}</p> : (
          <>
            <div className="me-choices">
              {(t.choices?.length ? t.choices : ["Оставить как есть"]).map((c) => <button key={c} disabled={busy === t.key} onClick={() => answer(t, c)}>{c}</button>)}
              {(t.options ?? []).map((o, i) => (
                <button key={i} className="me-opt" disabled={busy === t.key} onClick={() => answer(t, "", i)}>
                  {o.url && <img src={o.url} alt="" />}{o.label || `вариант ${i + 1}`}
                </button>
              ))}
            </div>
            <div className="me-own">
              <VoiceInput value={own[t.key] ?? ""} placeholder="Свой ответ" onValueChange={(v) => setOwn({ ...own, [t.key]: v })}
                onKeyDown={(e) => { if (e.key === "Enter" && own[t.key]?.trim()) answer(t, own[t.key]); }} />
              <button disabled={!own[t.key]?.trim() || busy === t.key} onClick={() => answer(t, own[t.key])}>Ответить</button>
              <button disabled={busy === t.key} onClick={() => act(t.key, () => api.meSeen(t.key))}>Не сейчас</button>
            </div>
          </>
        )}
      </div>
    </li>
  );
  const row = (t: MeTask) => t.kind === "answer" && t.subject ? ask(t) : (
    <li key={t.kind + t.key} className="me-row">
      <div className="me-text">
        <b>{t.video ?? t.title}</b>
        {t.video && <p className={t.kind === "answer" ? "me-q" : "small muted"}>{t.title}</p>}
      </div>
      <div className="me-btns">
        {t.kind === "place" ? (
          <>
            <select value={pick[t.key] ?? ""} onChange={(e) => setPick({ ...pick, [t.key]: e.target.value })} aria-label="Ролик для файла">
              <option value="">— ролик —</option>
              {(vids.data ?? []).map((v: { id: string; title?: string }) => <option key={v.id} value={v.id}>{v.title ?? v.id}</option>)}
            </select>
            <button disabled={!pick[t.key] || busy === t.key} onClick={() => act(t.key, () => api.mePlace(t.path!, pick[t.key]))}>Отнести</button>
          </>
        ) : (
          <>
            <Link className="btn" to={t.link}>Открыть</Link>
            {t.kind === "watch" && t.file && <a className="btn" href={t.file} download>⬇ Скачать MP4</a>}{/* 19.11: «мне нужна кнопка… скачать с ноутбука» */}
            <button disabled={busy === t.key} onClick={() => act(t.key, () => api.meSeen(t.key))}>Посмотрела</button>
          </>
        )}
      </div>
    </li>
  );
  return (
    <>
      {heading}
      {carRows.length > 0 && (
        <section className="section">
          <h2>Оценить карусель <span className="muted small">{carRows.length}</span></h2>
          <ul className="me-list">{carRows.map(({ c, k }) => (
            <li key={k} className="me-row">
              <div className="me-text"><b>Карусель «{c.title || c.name}»</b><p className="small muted">{c.slides.length} слайдов{c.review?.taste_score ? ` · Критик ${c.review.taste_score}` : ""}</p></div>
              <div className="me-btns"><Link className="btn" to={`/carousels#${c.id}`}>Открыть</Link><button onClick={() => seeCar(k)}>Посмотрела</button></div>
            </li>))}</ul>
        </section>
      )}
      {data.tasks.length === 0 && carRows.length === 0 && <p className="me-empty">От вас сейчас ничего не нужно.</p>}
      {!!data.fixing?.length && (
        <section className="section me-fixing">
          <h2>Чинит Claude <span className="muted small">{data.fixing.length}</span></h2>
          <ul className="me-list">
            {data.fixing.map((f) => (
              <li key={f.subject}><Link to={f.link}>{f.video}</Link> <span className="small muted">{f.version} · {f.stage}</span>
                {f.why && <span className="small"> — {f.why}</span>}</li>
            ))}
          </ul>
        </section>
      )}
      {GROUPS.map(([k, label]) => {
        const part = data.tasks.filter((t) => t.kind === k);
        // 13.11 её правка (studio-ui п. 61): вопросы по ролику — одной карточкой без видео (видео = «согласуй финал»), ссылка на страницу ролика
        if (k === "answer" && part.length) {
          const by = new Map<string, MeTask[]>();
          part.forEach((t) => by.set(t.subject ?? "", [...(by.get(t.subject ?? "") ?? []), t]));
          return (
            <section className="section" key={k}>
              <h2>Вопросы <span className="muted small">{part.length}</span></h2>
              {[...by].map(([subj, qs]) => (
                <div className="me-qgroup" key={subj}>
                  <h3>{subj ? <>По ролику «{qs[0].video}»: {qs.length} {qs.length === 1 ? "вопрос" : qs.length < 5 ? "вопроса" : "вопросов"} <Link className="small" to={qs[0].link}>страница ролика →</Link></> : "Общие вопросы"}</h3>
                  <ul className="me-list">{qs.map((t) => (t.subject ? ask(t) : row(t)))}</ul>
                </div>
              ))}
            </section>
          );
        }
        return part.length ? (
          <section className="section" key={k}>
            <h2>{label} <span className="muted small">{part.length}</span></h2>
            <ul className="me-list">{part.map(row)}</ul>
          </section>
        ) : null;
      })}
      {data.done.length > 0 && (
        <details className="me-done">
          <summary className="small muted">Уже решено ({data.done.length})</summary>
          <ul className="me-list">
            {data.done.map((d) => (
              <li key={d.key} className="me-row small">
                <span>{d.video} <span className="muted">— {d.what}, {d.time.slice(5, 16).replace("T", " ")}</span></span>
                <button className="me-btns" disabled={busy === d.key} onClick={() => act(d.key, () => api.meUnseen(d.key))}>Вернуть</button>
              </li>
            ))}
          </ul>
        </details>
      )}
    </>
  );
}
