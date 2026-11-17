import { VoiceTextarea } from "../ui/VoiceField";
// «Threads» (её «да» 16.11: «отдельная страница… по дизайну как в "плане", чтобы там и одобрялось и одновременно шла публикация»):
// режим на 4 недели, «Ждёт тебя» — черновики (одобрить / править / убрать), очередь одобренных, опубликованные со ссылками,
// папка «Темы постов» (предлагает Claude). Данные: knowledge/threads.json; публикует служба tools/threads_queue.py.
import { useState } from "react";
import { api, type ThreadsPost } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import "./threads.css";

function Draft({ p, topic, onDone }: { p: ThreadsPost; topic?: string; onDone: () => void }) {
  const [text, setText] = useState(p.text);
  const [busy, setBusy] = useState(false);
  const set = (status?: string) => {
    setBusy(true);
    api.threadsSet(p.id, { ...(status ? { status } : {}), ...(text !== p.text ? { text } : {}) })
      .then(onDone, (e: Error) => alert(`Не сохранилось: ${e.message}`)).finally(() => setBusy(false));
  };
  return (
    <div className="pm-card th-draft">
      {topic && <small className="th-topic">{topic}</small>}
      <VoiceTextarea value={text} rows={Math.min(12, Math.ceil(text.length / 48) + 2)} onValueChange={setText} />
      <div className="th-row">
        <span className={text.length > 500 || text.includes("—") ? "th-over" : "muted"}>{text.length} / 500{text.includes("—") ? " · уберите длинное тире «—»" : ""}</span>
        <button disabled={busy || text.length > 500 || text.includes("—")} className="th-ok" onClick={() => set("approved")}>Одобрить</button>
        {text !== p.text && <button disabled={busy || text.length > 500} onClick={() => set()}>Сохранить правку</button>}
        <button disabled={busy} className="bd-drop" onClick={() => set("rejected")}>Убрать</button>
      </div>
    </div>
  );
}

export default function Threads() {
  const { data: d, error, reload } = useLoad(api.threads);
  if (error) return <Problem error={error} />;
  if (!d) return <p className="muted">Загружаю…</p>;
  const topic = (id?: string) => d.topics.find((t) => t.id === id)?.title;
  const drafts = d.posts.filter((p) => p.status === "draft");
  const queue = d.posts.filter((p) => p.status === "approved");
  const done = d.posts.filter((p) => p.status === "published").reverse();
  const day = Math.floor((Date.now() - new Date(d.regime.start).getTime()) / 864e5) + 1;
  const steps = d.regime.per_day_by_day;
  const dt = (n: number) => { const x = new Date(d.regime.start); x.setDate(x.getDate() + n - 1); return x.toLocaleDateString("ru-RU", { day: "numeric", month: "numeric" }); };
  const perDay = steps.filter(([d0]) => day >= d0).at(-1)?.[1] ?? 1;
  return (
    <div className="pm">
      <section className="pm-goal">
        <span className="pm-chip">Threads · @bak.dariya</span>
        <h1>Посты продают Студию и обучение ИИ, без нарушений правил</h1>
        <div className="th-regime">
          {steps.map(([d0, n], i) => {
            const end = steps[i + 1]?.[0];
            return <div key={d0} className={`th-week${day >= d0 && (!end || day < end) ? " on" : ""}`}>
              <b>{end ? `дни ${d0}–${end - 1}` : `с ${d0}-го дня`}</b>
              <small>{dt(d0)}{end ? `–${dt(end - 1)}` : " и дальше"}</small><span>{n} {n === 1 ? "пост" : "поста"} в день</span></div>;
          })}
          <div className="th-week"><b>окна (МСК)</b><span>{d.regime.windows_msk.join(" · ")}</span></div>
        </div>
        <ul className="th-rules">{d.regime.rules.map((r) => <li key={r}>{r}</li>)}</ul>
      </section>

      <section className="pm-you">
        <h2>Ждёт тебя <i>{drafts.length}</i></h2>
        <p className="th-hint">Одобренные посты выходят сами в окна режима, сегодня — до {perDay}. Если одобренных нет, публикация стоит.</p>
        {drafts.length === 0 ? <p>Черновиков нет — Claude допишет.</p> : drafts.map((p) => <Draft key={p.id} p={p} topic={topic(p.topic)} onDone={reload} />)}
      </section>

      <section className="pm-now">
        <h2>Очередь <i className="th-n">{queue.length}</i></h2>
        {queue.length === 0 ? <p className="muted">Пусто — одобри черновик слева.</p> : queue.map((p, i) => (
          <div key={p.id} className="pm-card on"><span>{i === 0 ? "следующий" : `${i + 1}-й`}</span>{p.text.slice(0, 140)}…
            {p.error && <p className="th-over">Ошибка публикации: {p.error}</p>}
            <button className="th-back" onClick={() => api.threadsSet(p.id, { status: "draft" }).then(reload)}>вернуть в черновики</button></div>
        ))}
        <h2 className="th-h2">Опубликовано <i className="th-n">{done.length}</i></h2>
        {done.map((p) => (
          <a key={p.id} className="pm-card th-pub" href={p.url} target="_blank" rel="noreferrer">
            <small>{p.published_at?.slice(0, 16).replace("T", " ")}</small>{p.text.slice(0, 120)}… →</a>
        ))}
      </section>

      <h2 className="pm-h">Темы постов — предлагает Claude</h2>
      <section className="th-topics">
        {d.topics.map((t) => (
          <div key={t.id} className="th-topic-card"><b>{t.title}</b><span>{t.why}</span>{t.from && <small className="muted">из: {t.from}</small>}</div>
        ))}
      </section>
    </div>
  );
}
