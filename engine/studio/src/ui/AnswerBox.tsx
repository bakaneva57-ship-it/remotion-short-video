// Поле ответа рядом с вопросом Студии (её решение 17.11, t-ui-answer-fields): текст + «Отправить».
// Ответ сохраняет вызывающий (в Базу и файл), Claude читает его через `tools/factory note news`.
import { useRef, useState } from "react";
import "./kit.css";

export function AnswerBox({ onSend, answers = [], placeholder = "Твой ответ…" }: { onSend: (text: string) => Promise<unknown>; answers?: { time: string; text: string }[]; placeholder?: string }) {
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState("");
  // 17.11 её просьба: голосовой ввод. 18.11: диктовка браузера — «service-not-allowed», поэтому пишем звук
  // и распознаём локально на Mac (GigaAM, /api/transcribe) — без интернета и чужих сервисов.
  const rec = useRef<MediaRecorder | null>(null);
  const [listening, setListening] = useState(false);
  const Rec = typeof MediaRecorder !== "undefined" && !!navigator.mediaDevices;
  const mic = async () => {
    if (listening) { rec.current?.stop(); return; }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const r = new MediaRecorder(stream); const parts: Blob[] = [];
      r.ondataavailable = (e) => parts.push(e.data);
      r.onstop = () => {
        stream.getTracks().forEach((t) => t.stop()); setListening(false); setMsg("распознаю…");
        fetch("/api/transcribe", { method: "POST", body: new Blob(parts, { type: r.mimeType }) })
          .then((x) => x.ok ? x.json() : x.text().then((t) => Promise.reject(new Error(t))))
          .then((d: { text: string }) => { setText((v) => (v ? v + " " : "") + d.text); setMsg(""); }, (e: Error) => setMsg(`не распозналось: ${e.message.slice(0, 120)}`));
      };
      rec.current = r; r.start(); setListening(true); setMsg("говори… нажми ■, когда закончишь");
    } catch (e) { setMsg(`микрофон: ${(e as Error).message}`); }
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
