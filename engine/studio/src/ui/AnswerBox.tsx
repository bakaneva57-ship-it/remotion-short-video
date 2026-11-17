import { VoiceTextarea } from "./VoiceField";
// Поле ответа рядом с вопросом Студии (её решение 17.11, t-ui-answer-fields): текст + «Отправить».
// Ответ сохраняет вызывающий (в Базу и файл), Claude читает его через `tools/factory note news`.
import { useState } from "react";
import "./kit.css";

export function AnswerBox({ onSend, answers = [], placeholder = "Твой ответ…" }: { onSend: (text: string) => Promise<unknown>; answers?: { time: string; text: string }[]; placeholder?: string }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  const send = () => {
    if (!text.trim() || busy) return;
    setBusy(true);
    onSend(text.trim()).then(() => { setText(""); setMsg("✓ отправлено, Claude увидит"); }, (e: Error) => setMsg(`не сохранилось: ${e.message}`)).finally(() => setBusy(false));
  };
  return (
    <div className="kit-answer">
      {answers.length > 0 && <ul className="kit-answers">{answers.slice(-2).map((a) => <li key={a.time}>{a.text}</li>)}</ul>}
      <div className="kit-answer-row">
        <VoiceTextarea rows={1} value={text} placeholder={placeholder} onValueChange={setText}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }} />

        <button type="button" disabled={busy || !text.trim()} onClick={send}>Отправить</button>
      </div>
      {msg && <small className="kit-msg">{msg}</small>}
    </div>
  );
}
