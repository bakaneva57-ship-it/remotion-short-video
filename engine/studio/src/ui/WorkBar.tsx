// Полоска «где сейчас ролик» (studio-work-v0.1): новые правки → «Отдать в работу» → этапы и к какому времени готово.
import { useEffect, useRef, useState } from "react";
import { api, type WorkState } from "../api";
import { Help } from "./marks";

const hm = (iso: string) => new Date(iso).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" });
const minutesTo = (iso: string) => Math.round((new Date(iso).getTime() - Date.now()) / 60000);

// bump — счётчик: карточка увеличивает его после новой правки/ответа, полоска перечитывает статус
export function WorkBar({ videoId, initial, bump = 0, onDone }: { videoId: string; initial: WorkState; bump?: number; onDone?: () => void }) {
  const [st, setSt] = useState<WorkState>(initial);
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const prevStage = useRef(initial.work?.stage);
  const w = st.work;
  const active = !!w && w.stage !== "done" && w.stage !== "failed";

  // пока ролик в работе — спрашиваем статус раз в 15 с; дошёл до «готово» — карточка перечитывает версии
  useEffect(() => {
    if (!active) return;
    const t = setInterval(() => api.workState(videoId).then(setSt, () => {}), 15000);
    return () => clearInterval(t);
  }, [active, videoId]);
  useEffect(() => {
    if (prevStage.current && prevStage.current !== "done" && w?.stage === "done") onDone?.();
    prevStage.current = w?.stage;
  }, [w?.stage, onDone]);
  useEffect(() => { if (bump) api.workState(videoId).then(setSt, () => {}); }, [bump, videoId]);

  const give = () => {
    setBusy(true);
    api.giveWork(videoId).then((r) => { setSt({ ...st, work: r.work, unsent: [] }); setErr(""); }, (e: Error) => setErr(e.message))
      .finally(() => setBusy(false));
  };

  if (!w && st.unsent.length === 0) return null;
  return (
    <div className={`workbar ${active ? "is-active" : ""} ${w?.overdue ? "is-late" : ""}`} aria-live="polite">
      {active && w && (
        <>
          <div className="workbar-head">
            <strong>{w.stage === "requested" ? "Ждёт Claude" : `В работе: ${w.stage_name}`}</strong>
            {w.eta && <span>{w.overdue ? `задерживается, обещал к ${hm(w.eta)}` : `готово примерно к ${hm(w.eta)}, через ${Math.max(1, minutesTo(w.eta))} мин`}</span>}
            <Help k="video.work" />
          </div>
          <ol className="workbar-steps">
            {w.steps.map((s) => <li key={s.stage} className={s.state}>{s.name}</li>)}
          </ol>
          {w.stage === "requested" && (
            <p className="small">{st.claude_alive ? "Claude на связи, возьмёт заказ в течение минуты."
              : "Claude не на связи: откройте чат на Mac. Заказ сохранён и не потеряется."}</p>)}
          {w.note && <p className="small muted">{w.note}</p>}
        </>
      )}
      {!active && w && (
        <div className="workbar-head">
          <span className="small">{w.stage === "done" ? `Последний заказ готов в ${hm(w.updated ?? w.requested)}` : `Заказ не вышел: ${w.note || "Claude напишет почему"}`}</span>
          <Help k="video.work" />
        </div>
      )}
      {!active && st.unsent.length > 0 && (
        <div className="row workbar-give">
          <span className="small">Новых правок и ответов: <b>{st.unsent.length}</b>. Уйдут одним заказом.</span>
          <button onClick={give} disabled={busy}>Отдать в работу</button>
        </div>
      )}
      {active && st.unsent.length > 0 && <p className="small muted">Ещё правок: {st.unsent.length}, уйдут следующим заказом.</p>}
      {err && <span className="small status-fail">{err}</span>}
    </div>
  );
}
