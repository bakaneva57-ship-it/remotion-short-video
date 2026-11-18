import { forwardRef, useEffect, useRef, useState, type InputHTMLAttributes, type TextareaHTMLAttributes } from "react";
import "./voice.css";

let owner: symbol | null = null;
// t-voice-autosave (19.11): куски записи каждые 3 с уходят на сервер Студии, текст поля — в localStorage и маяком при уходе.
const pageKey = () => location.pathname + location.search + location.hash;
const newSid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
type Pending = { sid: string; field: string; started: string; parts: number };
function store(key: string, value?: string) {
  try { if (value === undefined) return localStorage.getItem(key) ?? ""; if (value) localStorage.setItem(key, value); else localStorage.removeItem(key); } catch { /* приватное окно */ }
  return "";
}
function beacon(field: string, text: string) {
  if (!text.trim()) return;
  try { navigator.sendBeacon("/api/voice/text-draft", new Blob([JSON.stringify({ page: pageKey(), field, text })], { type: "text/plain" })); } catch { /* нет сети */ }
}
function DictationButton({ onText, disabled, field }: { onText: (text: string) => void; disabled?: boolean; field: string }) {
  const [phase, setPhase] = useState("idle");
  const [error, setError] = useState("");
  const [recording, setRecording] = useState<Blob | null>(null);
  const [url, setUrl] = useState("");
  const id = useRef(Symbol());
  const alive = useRef(true);
  const recorder = useRef<MediaRecorder | null>(null);
  const stream = useRef<MediaStream | null>(null);
  const request = useRef<AbortController | null>(null);
  const callback = useRef(onText); callback.current = onText;
  const sid = useRef("");
  const [pending, setPending] = useState<Pending | null>(null);
  useEffect(() => {
    fetch(`/api/voice/pending?page=${encodeURIComponent(pageKey())}`).then(r => r.ok ? r.json() : []).then((list: Pending[]) => {
      const mine = list.filter(p => p.field === field).pop(); if (mine && alive.current) setPending(mine);
    }).catch(() => {});
  }, [field]);
  const finish = (s: string) => { if (s) void fetch(`/api/voice/${s}/done`, { method: "POST", keepalive: true }).catch(() => {}); };
  const recover = async (p: Pending) => {
    setPhase("transcribing"); setError("");
    try {
      const r = await fetch(`/api/voice/${p.sid}/transcribe`, { method: "POST" }); const d = await r.json();
      if (!r.ok) throw new Error(d.detail || "Не удалось распознать");
      if (d.text) callback.current(String(d.text).trim());
      finish(p.sid); setPending(null); setPhase("idle");
    } catch (e) { setError((e as Error).message.slice(0, 240)); setPhase("error"); }
  };
  const supported = typeof MediaRecorder !== "undefined" && !!navigator.mediaDevices?.getUserMedia;
  const release = () => { stream.current?.getTracks().forEach(t => t.stop()); stream.current = null; if (owner === id.current) owner = null; };
  useEffect(() => { alive.current = true; return () => {
    alive.current = false; request.current?.abort();
    if (recorder.current?.state === "recording") recorder.current.stop();
    release();
  }; }, []);
  useEffect(() => {
    if (!recording) { setUrl(""); return; }
    const u = URL.createObjectURL(recording); setUrl(u); return () => URL.revokeObjectURL(u);
  }, [recording]);
  const recognize = async (blob: Blob) => {
    setPhase("transcribing"); setError("");
    const abort = new AbortController(); request.current = abort;
    try {
      const response = await fetch("/api/transcribe", { method: "POST", body: blob, signal: abort.signal });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Не удалось распознать запись");
      const text = String(data.text || "").trim();
      if (!text) throw new Error("Не слышно слов. Можно повторить распознавание или записать ещё раз.");
      if (!alive.current) return;
      callback.current(text); finish(sid.current); sid.current = ""; setRecording(null); setPhase("idle");
    } catch (e) {
      if (alive.current) { setError((e as Error).message.slice(0, 240)); setPhase("error"); }
    }
  };
  const start = async () => {
    if (phase === "recording") { if (recorder.current?.state === "recording") recorder.current.stop(); return; }
    if (owner) { setError("Сначала останови запись в другом поле."); return; }
    owner = id.current; setPhase("starting"); setError("");
    try {
      const s = await navigator.mediaDevices.getUserMedia({ audio: true });
      if (!alive.current) { s.getTracks().forEach(t => t.stop()); release(); return; }
      stream.current = s;
      const r = new MediaRecorder(s); recorder.current = r;
      const parts: Blob[] = [];
      const s0 = newSid(); sid.current = s0; let seq = 0;
      r.ondataavailable = e => {
        if (!e.data.size) return; parts.push(e.data);
        void fetch(`/api/voice/${s0}/chunk?seq=${seq++}&page=${encodeURIComponent(pageKey())}&field=${encodeURIComponent(field)}`, { method: "POST", body: e.data, keepalive: e.data.size < 60000 }).catch(() => {});
      };
      r.onerror = () => { r.onstop = null; release(); if (alive.current) { setError("Запись прервалась. Проверь микрофон и попробуй ещё раз."); setPhase("error"); } };
      r.onstop = () => {
        release(); if (!alive.current) return;
        const blob = new Blob(parts, { type: r.mimeType }); setRecording(blob);
        if (blob.size) void recognize(blob);
        else { setError("Запись пустая. Попробуй ещё раз."); setPhase("error"); }
      };
      r.start(3000); setPhase("recording");
    } catch (e) {
      release(); if (alive.current) {
        setError((e as Error).name === "NotAllowedError" ? "Разреши доступ к микрофону в браузере и нажми ещё раз." : `Микрофон недоступен: ${(e as Error).message}`);
        setPhase("error");
      }
    }
  };
  return <>
    <button type="button" className={`voice-mic ${phase === "recording" ? "recording" : ""}`}
      disabled={disabled || !supported || phase === "starting" || phase === "transcribing"}
      title={supported ? "Сказать голосом" : "Микрофон недоступен в этом браузере"}
      aria-label={phase === "recording" ? "Остановить запись" : "Записать голосом"}
      aria-pressed={phase === "recording"} onClick={() => void start()}>{phase === "recording" ? "■" : phase === "transcribing" ? "…" : "🎙"}</button>
    <div className="voice-status" role="status" aria-live="polite">
      {phase === "recording" && "Записываю… Нажми ■, когда закончишь."}
      {phase === "starting" && "Подключаю микрофон…"}
      {phase === "transcribing" && "Распознаю… Текст появится здесь."}
      {error && <span>{error}</span>}
      {pending && phase === "idle" && <span className="voice-recovery">Есть незаконченная запись ({pending.started.slice(11, 16)}, ~{pending.parts * 3} с) <button type="button" onClick={() => void recover(pending)}>Распознать и вставить</button><button type="button" onClick={() => { finish(pending.sid); setPending(null); }}>Не нужна</button></span>}
      {error && recording && <span className="voice-recovery"><button type="button" disabled={phase === "transcribing"} onClick={() => void recognize(recording)}>Повторить распознавание</button>{url && <a href={url} download={`голосовая-правка.${recording.type.includes("mp4") ? "m4a" : "webm"}`}>Скачать запись</a>}</span>}
    </div>
  </>;
}

type Common = { value: string; onValueChange: (value: string) => void; onDictated?: (value: string) => void };
type AreaProps = Omit<TextareaHTMLAttributes<HTMLTextAreaElement>, "value" | "onChange"> & Common;
type InputProps = Omit<InputHTMLAttributes<HTMLInputElement>, "value" | "onChange"> & Common;
function useDraft(value: string, change: Common["onValueChange"], field: string) {
  const key = `voice-draft:${pageKey()}:${field}`;
  const latest = useRef(value); latest.current = value;
  useEffect(() => { const saved = store(key); if (saved && !latest.current) change(saved); // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  useEffect(() => { const t = setTimeout(() => store(key, value), 400); return () => clearTimeout(t); }, [key, value]);
  useEffect(() => {
    const out = () => beacon(field, latest.current);
    const vis = () => { if (document.visibilityState === "hidden") out(); };
    addEventListener("pagehide", out); document.addEventListener("visibilitychange", vis);
    return () => { out(); removeEventListener("pagehide", out); document.removeEventListener("visibilitychange", vis); };
  }, [field]);
}
const fieldName = (p: { name?: string; id?: string; placeholder?: string; "aria-label"?: string }) => (p.name || p.id || p["aria-label"] || p.placeholder || "поле").slice(0, 80);
function useAppend(value: string, change: Common["onValueChange"], dictated: Common["onDictated"], maxLength?: number) {
  const latest = useRef(value); latest.current = value;
  return (text: string) => {
    const next = (latest.current + (latest.current && !/\s$/.test(latest.current) ? " " : "") + text).slice(0, maxLength);
    latest.current = next; change(next); dictated?.(next);
  };
}
export const VoiceTextarea = forwardRef<HTMLTextAreaElement, AreaProps>(function VoiceTextarea({ value, onValueChange, onDictated, ...props }, ref) {
  const append = useAppend(value, onValueChange, onDictated, props.maxLength);
  const field = fieldName(props); useDraft(value, onValueChange, field);
  return <div className="voice-field voice-area"><textarea {...props} ref={ref} value={value} onChange={e => onValueChange(e.target.value)} /><DictationButton field={field} disabled={props.disabled || props.readOnly} onText={append} /></div>;
});
export const VoiceInput = forwardRef<HTMLInputElement, InputProps>(function VoiceInput({ value, onValueChange, onDictated, ...props }, ref) {
  const append = useAppend(value, onValueChange, onDictated, props.maxLength);
  const field = fieldName(props); useDraft(value, onValueChange, field);
  return <div className="voice-field voice-input"><input {...props} ref={ref} value={value} onChange={e => onValueChange(e.target.value)} /><DictationButton field={field} disabled={props.disabled || props.readOnly} onText={append} /></div>;
});
