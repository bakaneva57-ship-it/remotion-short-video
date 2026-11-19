// «Исследования» (её просьба 20.11: «где найти длинные классные исследования… открывать по кнопке… чтобы можно было переслать»).
// Полные тексты из knowledge/research: «Для тебя» (бизнес, рынки, продукты, чужие реализации) и «Для работы завода».
// Короткие выводы-карточки остаются в «Выводах»; здесь — целиком. «Переслать» открывает чистую страницу → ⌘P → PDF.
import { useEffect, useState } from "react";
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { VoiceTextarea } from "../ui/VoiceField";

type Note = { id: string; time: string; text: string };

// 20.11 её просьба: отвечать на исследование текстом и голосом → База feedback.said (shelf:research/<файл>) → заказ Claude.
function Answer({ file }: { file: string }) {
  const [notes, setNotes] = useState<Note[]>([]);
  const [text, setText] = useState("");
  const [state, setState] = useState("");
  const load = () => api.researchNotes(file).then(setNotes, () => {});
  useEffect(() => { setNotes([]); setText(""); setState(""); void load(); }, [file]);
  const send = () => { if (!text.trim()) return; setState("Сохраняю…");
    api.researchNote(file, text).then(() => { setText(""); setState("Сохранено — Claude ответит в чате и поправит исследование"); void load(); }, (e: Error) => setState(e.message)); };
  return (
    <div className="pm-card" style={{ marginBottom: 10 }}>
      <b>Твой вопрос или ответ к исследованию</b> <span className="muted">— можно голосом (микрофон в поле)</span>
      {notes.map((n) => <div key={n.id} style={{ margin: "6px 0" }}><small className="muted">{n.time.slice(5, 16).replace("T", " ")}</small> {n.text}</div>)}
      <div style={{ display: "flex", gap: 8, marginTop: 6 }}>
        <VoiceTextarea value={text} rows={2} placeholder="Что непонятно, что не подходит, на что ты смотришь иначе" onValueChange={setText} style={{ flex: 1 }} />
        <button className="th-ok" onClick={send} disabled={!text.trim()}>Отправить</button>
      </div>
      {state && <small className="muted">{state}</small>}
    </div>);
}

export default function Research() {
  const { data, error } = useLoad(api.research);
  const [open, setOpen] = useState<string | null>(null);
  const [html, setHtml] = useState("");
  const [tab, setTab] = useState<"her" | "inner">("her");
  const [q, setQ] = useState("");
  useEffect(() => { const h = decodeURIComponent(location.hash.slice(1)); if (h.endsWith(".md")) show(h); }, []);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  function show(f: string) { setOpen(f); history.replaceState(null, "", "#" + encodeURIComponent(f)); setHtml("Загружаю…"); api.researchDoc(f).then((d) => setHtml(d.html), (e: Error) => setHtml(e.message)); }
  const list = data.filter((r) => (tab === "her" ? r.for_her : !r.for_her) && (!q || (r.title + r.file).toLowerCase().includes(q.toLowerCase())));
  return (
    <div style={{ display: "grid", gridTemplateColumns: "minmax(260px,360px) 1fr", gap: 16, alignItems: "start" }}>
      <div>
        <div className="title-row"><h2>Исследования</h2></div>
        <div style={{ display: "flex", gap: 6, marginBottom: 8 }}>
          <button className={tab === "her" ? "th-ok" : ""} onClick={() => setTab("her")}>Для тебя · {data.filter((r) => r.for_her).length}</button>
          <button className={tab === "inner" ? "th-ok" : ""} onClick={() => setTab("inner")}>Для работы завода · {data.filter((r) => !r.for_her).length}</button>
        </div>
        <input placeholder="поиск: подарок, рынок, бот…" value={q} onChange={(e) => setQ(e.target.value)} style={{ width: "100%", marginBottom: 8 }} />
        {list.map((r) => (
          <div key={r.file} onClick={() => show(r.file)} className={`pm-card${open === r.file ? " on" : ""}`} style={{ cursor: "pointer", marginBottom: 6 }}>
            <small className="muted">{r.date} · {Math.max(1, Math.round(r.words / 200))} мин чтения</small><div>{r.title}</div>
          </div>))}
      </div>
      <div>
        {open ? <>
          <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
            <a className="btn" href={`/api/research/print/${encodeURIComponent(open)}`} target="_blank" rel="noreferrer">Переслать / PDF</a>
            <span className="muted">откроется чистая страница → ⌘P → «Сохранить как PDF»</span></div>
          <Answer file={open} />
          <article className="research-doc" style={{ maxWidth: 820, lineHeight: 1.55 }} dangerouslySetInnerHTML={{ __html: html }} />
        </> : <p className="muted">Выбери исследование слева. «Выводы» — короткие карточки, здесь — полный текст.</p>}
      </div>
    </div>
  );
}
