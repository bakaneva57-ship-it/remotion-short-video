// Поле ответа рядом с вопросом Студии (её решение 17.11, t-ui-answer-fields): текст + «Отправить».
// Ответ сохраняет вызывающий (в Базу и файл), Claude читает его через `tools/factory note news`.
import { useRef, useState } from "react";
import "./kit.css";

export function AnswerBox({ onSend, answers = [], placeholder = "Твой ответ…" }: { onSend: (text: string) => Promise<unknown>; answers?: { time: string; text: string }[]; placeholder?: string }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  // 17.11 её просьба: «добавить голосовой ввод… я голосом записываю, что мне понравилось». Диктовка браузера, ru-RU.
  const Rec = (window as unknown as { SpeechRecognition?: new () => any; webkitSpeechRecognition?: new () => any }).SpeechRecognition
    ?? (window as unknown as { webkitSpeechRecognition?: new () => any }).webkitSpeechRecognition;
  const rec = useRef<any>(null);
  const [listening, setListening] = useState(false);
  const mic = () => {
    if (listening) { rec.current?.stop(); return; }
    const r = new Rec!(); r.lang = "ru-RU"; r.continuous = true; r.interimResults = false;
    r.onresult = (e: any) => { const t = Array.from(e.results as ArrayLike<any>).slice(e.resultIndex).map((x) => x[0].transcript).join(" ");
      setText((v) => (v ? v + " " : "") + t.trim()); };
    r.onend = () => setListening(false); r.onerror = (e: any) => setMsg(`микрофон: ${e.error}`);
    rec.current = r; r.start(); setListening(true);
  };
  const send = () => {
    if (!text.trim() || busy) return;
    setBusy(true);
    onSend(text.trim()).then(() => { setText(""); setMsg("✓ отправлено, Claude увидит"); }, (e: Error) => setMsg(`не сохранилось: ${e.message}`)).finally(() => setBusy(false));
  };
  return (
    <div className="kit-answer">
      {answers.length > 0 && <ul className="kit-answers">{answers.slice(-2).map((a) => <li key={a.time}>{a.text}</li>)}</ul>}
      <div className="kit-answer-row">
        <textarea rows={1} value={text} placeholder={placeholder} onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }} />
        {Rec && <button type="button" className={listening ? "kit-mic on" : "kit-mic"} title="Сказать голосом" onClick={mic}>{listening ? "■" : "🎙"}</button>}
        <button type="button" disabled={busy || !text.trim()} onClick={send}>Отправить</button>
      </div>
      {msg && <small className="kit-msg">{msg}</small>}
    </div>
  );
}
