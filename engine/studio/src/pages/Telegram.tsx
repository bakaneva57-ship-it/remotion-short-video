// Черновики канала «Тихое место» и авторские правки.
import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { api, type TgPost } from "../api";
import { VoiceTextarea } from "../ui/VoiceField";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import "./threads.css";

function Post({ p, onDone }: { p: TgPost; onDone: () => void }) {
  const [saved, setSaved] = useState<TgPost | null>(null);
  const [edit, setEdit] = useState<{ before: string; text: string } | null>(null);
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const post = saved ?? p;
  const text = edit?.text ?? post.text;

  async function save(body: Parameters<typeof api.telegramSet>[1]) {
    setBusy(true);
    setMessage("");
    try {
      const result = await api.telegramSet(p.id, body);
      setSaved(result.post);
      if (body.note !== undefined) setNote("");
      if (body.text !== undefined) setEdit(null);
      setMessage(body.note !== undefined ? "Правка сохранена в Базе" : "Сохранено");
      if (result.post.status !== post.status) onDone();
    } catch (error) {
      setMessage(`Не сохранилось: ${(error as Error).message}`);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="pm-card th-draft">
      <small className="th-topic">{p.date} · {p.title}</small>
      {edit ? (
        <VoiceTextarea value={text} rows={Math.min(24, Math.ceil(text.length / 60) + 4)}
          name={`Текст ${p.id}`} aria-label={`Текст поста ${p.title}`}
          disabled={busy} onValueChange={(value) => setEdit({ ...edit, text: value })} />
      ) : <p style={{ whiteSpace: "pre-wrap", overflowWrap: "anywhere" }}>{post.text}</p>}
      {p.note && <p className="muted">{p.note}</p>}
      {p.sources && p.sources.length > 0 && <p className="muted">Источники: {p.sources.map((u, i) => /^https?:\/\//.test(u)
        ? <a key={u} href={u} target="_blank" rel="noreferrer">[{i + 1}] </a>
        : <span key={u}>{u} </span>)}</p>}
      <div className="th-row">
        <span className="muted">{text.length} знаков</span>
        {edit ? <>
          <button className="th-ok" disabled={busy || !text.trim() || text === edit.before}
            onClick={() => void save({ text, before: edit.before })}>Сохранить текст</button>
          <button disabled={busy} onClick={() => setEdit(null)}>Отменить</button>
        </> : <>
          <button disabled={busy} onClick={() => setEdit({ before: post.text, text: post.text })}>Править текст прямо тут</button>
          {post.status === "draft" && <button disabled={busy} className="th-ok" onClick={() => void save({ status: "approved" })}>Одобрить</button>}
          {post.status === "draft" && <button disabled={busy} className="bd-drop" onClick={() => void save({ status: "rejected" })}>Убрать</button>}
        </>}
        <button disabled={busy} onClick={() => navigator.clipboard.writeText(text)}>Скопировать</button>
      </div>
      <form style={{ marginTop: 16 }} onSubmit={(event) => { event.preventDefault(); if (!busy && note.trim()) void save({ note }); }}>
        <label htmlFor={`tg-note-${p.id}`}>Правка</label>
        <VoiceTextarea id={`tg-note-${p.id}`} value={note} rows={2}
          placeholder="Что поменять в посте" disabled={busy} onValueChange={setNote} />
        <div className="th-row">
          <button type="submit" disabled={busy || !note.trim()}>Отправить правку</button>
          <span className="muted" role="status">{message}</span>
        </div>
      </form>
    </div>
  );
}

export default function Telegram() {
  const { data: d, error, reload } = useLoad(api.telegram);
  const [params] = useSearchParams();
  if (error) return <Problem error={error} />;
  if (!d) return <p className="muted">Загружаю…</p>;
  const selectedId = params.get("post");
  if (selectedId) {
    const selected = d.posts.find((p) => p.id === selectedId);
    return (
      <div className="pm">
        <Link to="/telegram">Все посты Telegram</Link>
        <h1>Ок для канала?</h1>
        {selected ? <Post key={selected.id} p={selected} onDone={reload} /> : <p>Пост не найден.</p>}
      </div>
    );
  }
  const drafts = d.posts.filter((p) => p.status === "draft");
  const ok = d.posts.filter((p) => p.status === "approved" || p.status === "published");
  return (
    <div className="pm">
      <section className="pm-goal"><span className="pm-chip">Telegram · {d.channel}</span>
        <h1>Посты её голосом по корпусу канала</h1></section>
      <section className="pm-you"><h2>Ждёт тебя <i>{drafts.length}</i></h2>
        {drafts.length === 0 ? <p>Черновиков нет — Claude допишет.</p> : drafts.map((p) => <Post key={p.id} p={p} onDone={reload} />)}</section>
      <section className="pm-now"><h2>Одобрено <i className="th-n">{ok.length}</i></h2>
        {ok.map((p) => <Post key={p.id} p={p} onDone={reload} />)}</section>
    </div>
  );
}
