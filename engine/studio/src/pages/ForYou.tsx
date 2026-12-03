import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { api, type MeTask } from "../api";
import { AnswerBox } from "../ui/AnswerBox";
import { WaitingMark } from "../ui/ReplyStatus";
import { Problem, useLoad } from "../ui/useLoad";

export default function ForYou() {
  const { data, error, reload } = useLoad(api.me);
  const questions = useLoad(api.meWaiting);
  const [busy, setBusy] = useState("");
  const [failure, setFailure] = useState("");
  const { hash } = useLocation();
  useEffect(() => {
    if ((data || questions.data) && hash === "#waiting") document.getElementById("waiting")?.scrollIntoView({ block: "start" });
  }, [data, questions.data, hash]);

  const act = async (key: string, run: () => Promise<unknown>) => {
    setBusy(key);
    setFailure("");
    try {
      await run();
      reload();
    } catch (e) {
      setFailure(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy("");
    }
  };
  const waiting = questions.data?.tasks ?? data?.tasks.filter((t) => ["answer", "inserts", "finding", "plan"].includes(t.kind)) ?? [];
  const ready = data?.tasks.filter((t) => t.kind === "watch") ?? [];
  const answer = (t: MeTask, text: string, pick?: number) => api.answer(t.subject!, t.key, text, pick).then(() => { questions.reload(); reload(); });

  return <>
    <header className="page-head"><h1>Мне</h1></header>
    {error && <Problem error={error} />}
    {!error && !data && <p className="muted">Загружаю…</p>}
    {failure && <p role="alert">{failure}</p>}
    {ready.length > 0 && <section className="section">
      <h2>Готово смотреть <small>{ready.length}</small></h2>
      <ul className="me-list">{ready.map((t) => <li key={t.key} className="me-row">
        <div className="me-text"><b>{t.video ?? t.title}</b>{t.video && <p className="small muted">{t.title}</p>}</div>
        <div className="me-btns">
          <Link className="btn" to={t.link}>Открыть</Link>
          {t.file && <a className="btn" href={t.file} download>Скачать MP4</a>}
          <button disabled={busy === t.key} onClick={() => act(t.key, () => api.meSeen(t.key))}>Посмотрела</button>
        </div>
      </li>)}</ul>
    </section>}
    <section className="section" id="waiting">
      {waiting.length > 0 && <>
        <h2>Ждёт твоего ответа <small>{waiting.length}</small></h2>
        <ul className="me-list">{waiting.map((t) => <li key={t.key} className="me-row me-ask">
          <div className="me-text">
            <WaitingMark />
            {t.video && <p><b>{t.video}</b></p>}
            {t.title && <p className="me-q">{t.title}</p>}
            {t.kind === "answer" && t.subject && <>
              <div className="me-choices">
                {t.choices?.map((choice) => <button key={choice} disabled={busy === t.key} onClick={() => act(t.key, () => answer(t, choice))}>{choice}</button>)}
                {t.options?.map((o, i) => <button className="me-opt" key={i} disabled={busy === t.key} onClick={() => act(t.key, () => answer(t, "", i))}>
                  {o.url && <img src={o.url} alt="" />}{o.label || `Вариант ${i + 1}`}
                </button>)}
              </div>
              <AnswerBox onSend={(text) => answer(t, text)} />
            </>}
          </div>
          <div className="me-btns"><Link className="btn" to={t.link}>Открыть</Link></div>
        </li>)}</ul>
      </>}
    </section>
    {data && !ready.length && !waiting.length && <p className="me-empty">Сейчас ничего не ждёт твоего внимания.</p>}
    {!!data?.done.length && <details className="me-done">
      <summary className="small muted">Уже просмотрено</summary>
      <ul className="me-list">{data.done.map((d) => <li key={d.key} className="me-row small">
        <span>{d.video} <span className="muted">{d.what}</span></span>
        <button disabled={busy === d.key} onClick={() => act(d.key, () => api.meUnseen(d.key))}>Вернуть</button>
      </li>)}</ul>
    </details>}
  </>;
}
