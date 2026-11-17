import { VoiceInput } from "./VoiceField";
// «Фраза → вставка → почему» (её правка 12.11, t-inserts-plan-ui): до монтажа она видит каждую вставку с контекстом
// и причиной, отвечает «да» / «нет» / «своя: …». Ответы идут в Базу (decision.recorded insert_pick) — так подбор учится.
// Рядом — размер и шрифт субтитров (t-caption-size-ui): сохранить → черновик пересобирается сам.
import { useEffect, useRef, useState } from "react";
import { api, type CapSettings, type PlanItem } from "../api";
import { useLoad } from "./useLoad";

const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
const SAID = { yes: "беру", no: "убрать", own: "своя" } as const;

function Row({ it, videoId, onSeek, onDone }: { it: PlanItem; videoId: string; onSeek: (s: number) => void; onDone: () => void }) {
  const [own, setOwn] = useState(it.own ?? "");
  const [open, setOpen] = useState(false);
  const [err, setErr] = useState("");
  const [saved, setSaved] = useState({ verdict: it.verdict, own: it.own ?? "" });
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState("");
  const inFlight = useRef(false);
  useEffect(() => {
    setSaved({ verdict: it.verdict, own: it.own ?? "" });
  }, [it.verdict, it.own]);
  const pick = async (v: NonNullable<PlanItem["verdict"]>, t = "") => {
    if (inFlight.current) return;
    inFlight.current = true;
    setSaving(true); setErr(""); setMessage("");
    try {
      await api.insertPick(videoId, it.id, v, t);
      setSaved({ verdict: v, own: t.trim() });
      setOpen(false); setMessage("Сохранено"); onDone();
    } catch (e) {
      setErr(e instanceof Error ? e.message : "Не удалось сохранить. Попробуйте ещё раз.");
    } finally {
      inFlight.current = false; setSaving(false);
    }
  };
  const isVid = it.url && /\.(mp4|mov|webm)$/i.test(it.url);
  return (
    <li className={`ip-row ${saved.verdict ? "ip-" + saved.verdict : ""}`} aria-busy={saving}>
      <button type="button" className="small-btn seek-btn" onClick={() => onSeek(it.at)}>▶ {mmss(it.at)}</button>
      <div className="ip-text">
        <div className="ip-phrase">«{it.phrase}»</div>
        {it.context && <div className="small muted">о чём: {it.context}</div>}
        <div><strong>Кадр:</strong> {it.scene}</div>
        <div className="small"><strong>Почему:</strong> {it.why}</div>
        {saved.verdict === "own" && <div className="small">Ваша задумка: {saved.own}</div>}
        {open && <div className="row">
          <VoiceInput value={own} onValueChange={setOwn} placeholder="Что показать здесь" aria-label="Своя вставка" disabled={saving}
            onKeyDown={(e) => { if (e.key === "Enter" && own.trim()) { e.preventDefault(); void pick("own", own); } }} autoFocus />
          <button type="button" onClick={() => pick("own", own)} disabled={saving || !own.trim()}>Сохранить</button></div>}
        <div className="small" role="status" aria-live="polite">{saving ? "Сохраняю…" : open ? "Напишите задумку и нажмите «Сохранить»" : message}</div>
        {err && <div className="small status-fail" role="alert">{err}</div>}
      </div>
      <div className="ip-pic">{it.url ? (isVid ? <video src={it.url} muted playsInline loop autoPlay /> : <img src={it.url} alt={it.scene} loading="lazy" />)
        : <span className="small muted">ищу кадр</span>}</div>
      <div className="ip-acts">
        {saved.verdict && <span className="chip">{SAID[saved.verdict as keyof typeof SAID]}</span>}
        <button type="button" className="small-btn" onClick={() => pick("yes")} disabled={saving} aria-pressed={saved.verdict === "yes"}>Да</button>
        <button type="button" className="small-btn" onClick={() => { setOwn(saved.own); setOpen((o) => !o); setMessage(""); setErr(""); }} disabled={saving} aria-expanded={open} aria-pressed={saved.verdict === "own"}>Своя</button>
        <button type="button" className="small-btn" onClick={() => pick("no")} disabled={saving} aria-pressed={saved.verdict === "no"}>Убрать</button>
      </div>
    </li>
  );
}

export function InsertsPlan({ videoId, onSeek }: { videoId: string; onSeek: (s: number) => void }) {
  const plan = useLoad(() => api.insertsPlan(videoId), [videoId]);
  if (!plan.data?.exists) return null;
  const left = plan.data.total - plan.data.decided;
  return (
    <section className="ip" aria-label="Вставки: фраза, кадр, почему">
      <div className="title-row"><h2>Вставки</h2>
        <span className="small muted">{left ? `ждут вашего ответа: ${left} из ${plan.data.total}. Монтаж — после ответов` : `все ${plan.data.total} отвечены — собираю по ним`}</span></div>
      {plan.data.norm?.need ? <p className={plan.data.total < plan.data.norm.need * 0.7 ? "small status-fail" : "small muted"}>
        Ролик {Math.round(plan.data.norm.duration)} с. По образцу стиля нужно около {plan.data.norm.need} вставок, предложено {plan.data.total}
        {plan.data.total < plan.data.norm.need * 0.7 ? " — мало, Claude должен добавить до сборки" : ""}.</p> : null}
      <ul className="ip-list">{plan.data.items.map((it) => <Row key={it.id} it={it} videoId={videoId} onSeek={onSeek} onDone={plan.reload} />)}</ul>
    </section>
  );
}

export function CaptionBox({ videoId, onRebuilt }: { videoId: string; onRebuilt: () => void }) {
  const cap = useLoad(() => api.captions(videoId), [videoId]);
  const [size, setSize] = useState<number | null>(null);
  const [font, setFont] = useState<string | null>(null);
  const [y, setY] = useState<number | null>(null);
  const [msg, setMsg] = useState("");
  const d: CapSettings | null | undefined = cap.data;
  const running = d?.status?.state === "run";
  useEffect(() => {  // пока идёт пересборка — спрашиваем раз в 5 с; кончилась → показываем новую версию
    if (!running) return;
    const t = setInterval(() => cap.reload(), 5000);
    return () => clearInterval(t);
  }, [running, cap]);
  const [was, setWas] = useState(false);
  useEffect(() => { if (was && !running) { onRebuilt(); setMsg("Готово: новая версия в плеере"); } setWas(running); }, [running]);  // eslint-disable-line react-hooks/exhaustive-deps
  if (!d?.exists) return null;
  const s = size ?? d.size, f = font ?? d.font, yy = y ?? d.y ?? 40;
  const save = () => api.setCaptions(videoId, s, f, yy).then(() => { setMsg("Пересобираю черновик, 2–4 минуты"); cap.reload(); }, (e: Error) => setMsg(e.message));
  return (
    <div className="cap-box">
      <strong className="small">Субтитры</strong>
      <label className="small">размер <input type="range" min={24} max={90} value={s} onChange={(e) => setSize(Number(e.target.value))} /> {s}</label>
      <label className="small" title="Где стоит подпись: 10 — у верха кадра, 80 — у низа">высота <input type="range" min={10} max={80} value={yy} onChange={(e) => setY(Number(e.target.value))} /> {yy < 30 ? "вверху" : yy < 55 ? "середина" : "внизу"} {yy}%</label>
      <select value={f} onChange={(e) => setFont(e.target.value)} aria-label="Шрифт субтитров">
        {Object.entries(d.fonts).map(([k, v]) => <option key={k} value={k}>{v}</option>)}</select>
      <span className="small" style={{ fontFamily: f === "playfair" ? "Playfair Display, serif" : f === "montserrat" ? "Montserrat, sans-serif" : "Inter, sans-serif", fontSize: Math.round(s / 2.6) }}>пример</span>
      <button type="button" className="small-btn" onClick={save} disabled={running || (s === d.size && f === d.font && yy === (d.y ?? 40))}>Пересобрать</button>
      {(running || msg) && <span className="small muted">{running ? d.status?.text : msg}</span>}
    </div>
  );
}

// Пакет к ролику (t-reel-package): описание для выкладки с «Скопировать» и музыка — под роликом и в «Мне»
export function ReelPackage({ videoId }: { videoId: string }) {
  const p = useLoad(() => api.reelPackage(videoId), [videoId]);
  const [ok, setOk] = useState(false);
  if (!p.data?.caption) return null;
  const copy = () => navigator.clipboard.writeText(p.data!.caption!).then(() => { setOk(true); setTimeout(() => setOk(false), 2000); });
  return (
    <details className="pkg">
      <summary className="small"><strong>Описание и музыка</strong> <button type="button" className="small-btn" onClick={(e) => { e.preventDefault(); copy(); }}>{ok ? "Скопировано" : "Скопировать описание"}</button></summary>
      <p className="pkg-text small">{p.data.caption}</p>
      {p.data.music && <p className="small"><strong>Музыка:</strong> {p.data.music}{p.data.music_why ? <span className="muted"> — {p.data.music_why}</span> : null}</p>}
    </details>
  );
}
