// «Telegram» (её «да» 19.11: «папка Telegram, чтобы выкладывать туда Telegram-посты… очень активно вести Telegram»).
// Черновики постов для канала её голосом: одобрить / править / убрать. Данные: projects/tg-channel/posts.json.
import { useState } from "react";
import { api, type TgPost } from "../api";
import { VoiceTextarea } from "../ui/VoiceField";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import "./threads.css";

function Post({ p, onDone }: { p: TgPost; onDone: () => void }) {
  const [text, setText] = useState(p.text);
  const [busy, setBusy] = useState(false);
  const set = (status?: string) => {
    setBusy(true);
    api.telegramSet(p.id, { ...(status ? { status } : {}), ...(text !== p.text ? { text } : {}) })
      .then(onDone, (e: Error) => alert(`Не сохранилось: ${e.message}`)).finally(() => setBusy(false));
  };
  return (
    <div className="pm-card th-draft">
      <small className="th-topic">{p.date} · {p.title}</small>
      <VoiceTextarea value={text} rows={Math.min(24, Math.ceil(text.length / 60) + 4)} onValueChange={setText} />
      {p.note && <p className="muted">{p.note}</p>}
      {p.sources && p.sources.length > 0 && <p className="muted">Источники: {p.sources.map((u, i) => <a key={u} href={u} target="_blank" rel="noreferrer">[{i + 1}] </a>)}</p>}
      <div className="th-row">
        <span className="muted">{text.length} знаков</span>
        <button disabled={busy} className="th-ok" onClick={() => set("approved")}>Одобрить</button>
        {text !== p.text && <button disabled={busy} onClick={() => set()}>Сохранить правку</button>}
        <button disabled={busy} onClick={() => navigator.clipboard.writeText(text)}>Скопировать</button>
        <button disabled={busy} className="bd-drop" onClick={() => set("rejected")}>Убрать</button>
      </div>
    </div>
  );
}

export default function Telegram() {
  const { data: d, error, reload } = useLoad(api.telegram);
  if (error) return <Problem error={error} />;
  if (!d) return <p className="muted">Загружаю…</p>;
  const drafts = d.posts.filter((p) => p.status === "draft");
  const ok = d.posts.filter((p) => p.status === "approved" || p.status === "published");
  return (
    <div className="pm">
      <section className="pm-goal"><span className="pm-chip">Telegram · {d.channel}</span>
        <h1>Посты её голосом по корпусу канала</h1></section>
      <section className="pm-you"><h2>Ждёт тебя <i>{drafts.length}</i></h2>
        {drafts.length === 0 ? <p>Черновиков нет — Claude допишет.</p> : drafts.map((p) => <Post key={p.id} p={p} onDone={reload} />)}</section>
      <section className="pm-now"><h2>Одобрено <i className="th-n">{ok.length}</i></h2>
        {ok.map((p) => <div key={p.id} className="pm-card on"><span>{p.date}</span>{p.text.slice(0, 160)}…
          <button className="th-back" onClick={() => navigator.clipboard.writeText(p.text)}>скопировать</button></div>)}</section>
    </div>
  );
}
