import { VoiceTextarea } from "./VoiceField";
// Чат с креативным директором (её решение 17.11: «в выводах дай возможность мне тебе ответить… общаться в чате на этой странице
// именно с упакованным креативным директором»). Сервер запускает Claude Code без окна, роль knowledge/roles/creative-director.md.
import { useEffect, useRef, useState } from "react";
import { api } from "../api";

type Msg = { who: "me" | "cd"; text: string; time: string; card?: string };

export function CdChat({ card, onCardUsed }: { card: string; onCardUsed: () => void }) {
  const [msgs, setMsgs] = useState<Msg[]>([]);
  const [busy, setBusy] = useState(false);
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  const box = useRef<HTMLDivElement>(null);
  const area = useRef<HTMLTextAreaElement>(null);
  const load = () => api.cdChat().then((d) => { setMsgs(d.messages); setBusy(d.busy); }, () => {});
  useEffect(() => { load(); const t = setInterval(load, 3000); return () => clearInterval(t); }, []);
  useEffect(() => { box.current?.scrollTo(0, box.current.scrollHeight); }, [msgs.length, busy]);
  useEffect(() => { if (card) area.current?.focus(); }, [card]);
  const send = () => {
    if (!text.trim() || busy) return;
    setErr("");
    api.cdSend(text, card).then(() => { setText(""); onCardUsed(); setBusy(true); load(); }, (e: Error) => setErr(e.message));
  };
  return (
    <aside style={{ position: "sticky", top: 16, display: "flex", flexDirection: "column", height: "calc(100vh - 32px)", background: "#111", color: "#eee", borderRadius: 18, padding: 14 }}>
      <b style={{ fontSize: 15 }}>Креативный директор</b>
      <span style={{ fontSize: 12, opacity: 0.6 }}>что снимать, хуки, сценарии, шанс залёта</span>
      <div ref={box} style={{ flex: 1, overflowY: "auto", margin: "10px 0", display: "flex", flexDirection: "column", gap: 8 }}>
        {msgs.length === 0 && <p style={{ fontSize: 13, opacity: 0.6 }}>Напиши, что хочешь снять, или ответь на вопрос из карточки слева.</p>}
        {msgs.map((m, i) => (
          <div key={i} style={{ alignSelf: m.who === "me" ? "flex-end" : "flex-start", maxWidth: "88%", background: m.who === "me" ? "#2b5cff" : "#222",
            padding: "8px 11px", borderRadius: 12, fontSize: 13, lineHeight: 1.45, whiteSpace: "pre-wrap" }}>
            {m.card && <div style={{ fontSize: 11, opacity: 0.75, marginBottom: 3 }}>↳ {m.card}</div>}
            {m.text.replace(/\*\*|^#+ /gm, "")}
          </div>))}
        {busy && <div style={{ fontSize: 13, opacity: 0.6 }}>думает… (обычно до минуты)</div>}
      </div>
      {card && <div style={{ fontSize: 12, opacity: 0.8, marginBottom: 4 }}>Ответ на: {card} <button onClick={onCardUsed} style={{ marginLeft: 6 }}>×</button></div>}
      {err && <div style={{ fontSize: 12, color: "#ff8080" }}>{err}</div>}
      <VoiceTextarea ref={area} value={text} onValueChange={setText} rows={3} placeholder="Сообщение…"
        onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }}
        style={{ width: "100%", boxSizing: "border-box", borderRadius: 10, padding: 8, fontSize: 13, background: "#1c1c1c", color: "#eee", border: "1px solid #333", resize: "none" }} />
      <button onClick={send} disabled={busy || !text.trim()} style={{ marginTop: 6, padding: "8px", borderRadius: 10 }}>{busy ? "Отвечает…" : "Отправить"}</button>
    </aside>
  );
}
