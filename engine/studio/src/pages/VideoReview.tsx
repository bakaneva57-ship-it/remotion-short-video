import { VoiceInput, VoiceTextarea } from "../ui/VoiceField";
// «Разбор ролика» (studio-work-v0.1): плеер, таймлайн-плёнка с дорожками плана, правка на секунду или на вставку,
// вопросы и выбор вставки из вариантов, статус заказа. Всё в одном экране (rules/studio-ui.md п. 2).
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { ReplyStatus, WaitingMark } from "../ui/ReplyStatus";
import { AnswerBox } from "../ui/AnswerBox";
import { api, img, type Question, type Target, type Timeline } from "../api";
import { Crumbs, Help } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";
import { WorkBar } from "../ui/WorkBar";
import { VideoMark } from "../ui/VideoMark";
import { CaptionBox, InsertsPlan, ReelPackage } from "../ui/InsertsPlan";

const tc = (s: number) => `${Math.floor(s / 60)}:${(s % 60).toFixed(1).padStart(4, "0").replace(".", ",")}`;
const secs = (x: string | null) => {
  const m = x?.match(/^(\d+):(\d+(?:[.,]\d+)?)$/);
  return m ? Number(m[1]) * 60 + Number(m[2].replace(",", ".")) : null;
};
const tcShort = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

// ---------- таймлайн ----------
function useWidth<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [w, setW] = useState(0);
  useEffect(() => {
    if (!ref.current) return;
    const ro = new ResizeObserver(([e]) => setW(e.contentRect.width));
    ro.observe(ref.current);
    return () => ro.disconnect();
  }, []);
  return [ref, w] as const;
}

function TimelineView({ id, tl, t, onSeek, target, onTarget }: {
  id: string; tl: Timeline; t: number; onSeek: (s: number) => void; target: Target | null; onTarget: (x: Target) => void;
}) {
  const dur = tl.duration ?? 1;
  const [ref, width] = useWidth<HTMLDivElement>();
  const dragging = useRef(false);
  const pct = (s: number) => `${(Math.max(0, Math.min(s, dur)) / dur) * 100}%`;
  const span = (a: number, b: number) => ({ left: pct(a), width: `${(Math.max(0.05, Math.min(b, dur) - a) / dur) * 100}%` });
  const at = (e: React.PointerEvent) => {
    const r = ref.current!.getBoundingClientRect();
    return Math.max(0, Math.min(dur, ((e.clientX - r.left) / r.width) * dur));
  };
  const frames = Math.max(16, Math.min(90, Math.round(width / 30)));
  const ticks = Array.from({ length: Math.floor(dur / 5) + 1 }, (_, i) => i * 5);
  const pick = (e: React.MouseEvent, x: Target) => { e.stopPropagation(); onTarget(x); onSeek(x.from); };
  const isSel = (x: Target) => target?.kind === x.kind && target.from === x.from;
  return (
    <section className="tl" aria-label="Таймлайн ролика">
      <div className="tl-names small muted" aria-hidden="true">
        <span />{["кадры", "подписи", "вставки", ...(tl.windows.length ? ["окна"] : []), "правки"].map((n) => <span key={n}>{n}</span>)}
      </div>
      <div className="tl-body" ref={ref}
        onPointerDown={(e) => { dragging.current = true; (e.target as Element).setPointerCapture?.(e.pointerId); onSeek(at(e)); }}
        onPointerMove={(e) => dragging.current && onSeek(at(e))}
        onPointerUp={() => { dragging.current = false; }}>
        <div className="tl-ruler">{ticks.map((s) => <span key={s} style={{ left: pct(s) }}>{tcShort(s)}</span>)}</div>
        <div className="tl-strip" style={{ backgroundImage: width ? `url(${api.stripUrl(id, tl.version)}&n=${frames})` : undefined }} />
        <div className="tl-lane">
          {tl.captions.map((c) => {
            const x: Target = { kind: "caption", from: c.from, to: c.to, label: `«${c.text}»` };
            return <button key={c.from} className={`tl-cap ${c.accent ? "accent" : ""} ${isSel(x) ? "sel" : ""}`} style={span(c.from, c.to)}
              title={`${tc(c.from)} ${c.text}`} onPointerDown={(e) => e.stopPropagation()} onClick={(e) => pick(e, x)}>{c.text}</button>;
          })}
        </div>
        <div className="tl-lane">
          {tl.inserts.map((i) => {
            const x: Target = { kind: "insert", n: i.n, from: i.from, to: i.to, label: `${i.kind_name} «${i.label}»` };
            return <button key={i.n} className={`tl-ins k-${i.kind} ${isSel(x) ? "sel" : ""}`} style={span(i.from, i.to)}
              title={`${tc(i.from)}–${tc(i.to)} ${i.kind_name}: ${i.label}`} onPointerDown={(e) => e.stopPropagation()} onClick={(e) => pick(e, x)}>
              <b>{i.kind_name}</b> {i.label}</button>;
          })}
        </div>
        {tl.windows.length > 0 && <div className="tl-lane">
          {tl.windows.map((w) => {
            const x: Target = { kind: "window", from: w.from, to: w.to, label: `окно «${w.label}»` };
            return <button key={w.from} className={`tl-ins k-window ${isSel(x) ? "sel" : ""}`} style={span(w.from, w.to)}
              onPointerDown={(e) => e.stopPropagation()} onClick={(e) => pick(e, x)}><b>окно</b> {w.label}</button>;
          })}
        </div>}
        <div className="tl-lane tl-pins">
          {tl.comments.filter((c) => c.at != null).map((c) => (
            <button key={c.event} className="tl-pin" style={{ left: pct(c.at as number) }} title={c.quote}
              onPointerDown={(e) => e.stopPropagation()} onClick={(e) => { e.stopPropagation(); onSeek(c.at as number); }} aria-label={`Правка на ${tc(c.at as number)}`} />
          ))}
          {tl.questions.map((q) => (
            <button key={q.id} className={`tl-q ${q.answered ? "done" : ""}`} style={{ left: pct(q.at) }} title={q.text}
              onPointerDown={(e) => e.stopPropagation()} onClick={(e) => { e.stopPropagation(); onSeek(q.at); }} aria-label={`Вопрос на ${tc(q.at)}`}>?</button>
          ))}
        </div>
        <div className="tl-head" style={{ left: pct(t) }} aria-hidden="true"><span>{tc(t)}</span></div>
      </div>
    </section>
  );
}

// ---------- выбор вставки и вопросы ----------
function Choice({ videoId, q, onAnswered }: { videoId: string; q: Question; onAnswered: (q: Question) => void }) {
  const [note, setNoteText] = useState("");
  const [msg, setNote] = useState("");
  const [err, setErr] = useState("");
  const answer = (pick: number) => api.answer(videoId, q.id, pick === -1 ? note : "", pick)
    .then((r) => { setErr(""); setNote(r.message ?? ""); onAnswered({ ...q, pick, answer: pick === -1 ? note : `выбрала: ${q.options?.[pick]?.label ?? pick + 1}` }); },
      (e: Error) => setErr(e.message));
  return (
    <div className="choice">
      <div className="choice-grid">
        {(q.options ?? []).map((o, i) => (
          <button key={i} className={`choice-opt ${q.pick === i ? "picked" : ""}`} disabled={q.answer != null} onClick={() => answer(i)}
            aria-label={`Выбрать: ${o.label ?? `вариант ${i + 1}`}`}>
            <span className="choice-media">{o.url && (/\.(mp4|mov|webm)$/i.test(o.src)
              ? <video src={o.url} muted loop playsInline preload="metadata" onMouseEnter={(e) => e.currentTarget.play()} onMouseLeave={(e) => e.currentTarget.pause()} />
              : <img src={o.url} alt="" />)}</span>
            <b className="small">{o.label ?? `вариант ${i + 1}`}</b>
            {o.why && <span className="small muted">{o.why}</span>}
          </button>
        ))}
      </div>
      {q.answer == null ? (
        <div className="row">
          <VoiceInput value={note} onValueChange={setNoteText} placeholder="Ни одна не подходит: чего не хватает?" aria-label="Чего не хватает" />
          <button className="small-btn" disabled={!note.trim()} onClick={() => answer(-1)}>Ни одна</button>
        </div>
      ) : q.pick === -1 && <p className="small muted">Ваш ответ: {q.answer}</p>}
      {err && <span className="small status-fail">{err}</span>}
      {msg && <span className="small muted">{msg}</span>}
    </div>
  );
}

export function Questions({ videoId, items, onSeek, onAnswered }: { videoId: string; items: Question[]; onSeek?: (s: number) => void; onAnswered: () => void }) {
  const [list, setList] = useState(items);
  useEffect(() => setList(items), [items]);
  const done = (q: Question) => { setList((l) => l.map((x) => (x.id === q.id ? q : x))); onAnswered(); };
  const open = list.filter((q) => q.answer == null);
  const shown = [...open, ...list.filter((q) => q.answer != null)];
  if (!list.length) return null;
  return (
    <div className="rv-questions">
      <div className="title-row"><span className="small"><strong>Вопросы Claude</strong>{open.length > 0 && <WaitingMark count={open.length} />}</span><Help k="video.questions" /></div>
      <ol className="small">
        {shown.map((q) => (
          <li key={q.id} className={q.answer != null ? "muted" : ""}>
            {onSeek && q.at != null && <button className="small-btn seek-btn" onClick={() => onSeek(q.at as number)}>▶ {tcShort(q.at)}</button>} {q.text} <ReplyStatus waiting={q.answer == null} reply={q.reply_status} />
            {q.kind === "insert" && (q.options ?? []).length > 0 ? <Choice videoId={q.subject || videoId} q={q} onAnswered={done} />
              : q.answer != null ? <div>Ваш ответ: {q.answer}</div> : (
                <>
                  {q.choices?.map((choice) => <button key={choice} onClick={() =>
                    api.answer(q.subject || videoId, q.id, choice).then(() => done({ ...q, answer: choice }), (e: Error) => alert(e.message))
                  }>{choice}</button>)}
                  <AnswerBox onSend={(text) => api.answer(q.subject || videoId, q.id, text).then(() => done({ ...q, answer: text }))} />
                </>
              )}
          </li>
        ))}
      </ol>
    </div>
  );
}

// ---------- страница ----------
export default function VideoReview() {
  const { id: raw = "" } = useParams();
  const id = decodeURIComponent(raw);
  const nav = useNavigate();
  const full = useLoad(() => api.video(id), [id]);
  useEffect(() => { if (id) api.meSeen(id).catch(() => {}); }, [id]);  // открыла ролик — задача «Посмотреть» закрыта
  const tl = useLoad(() => api.timeline(id), [id]);
  const player = useRef<HTMLVideoElement>(null);
  const [landscape, setLandscape] = useState(false);
  const [t, setT] = useState(0);
  const [target, setTarget] = useState<Target | null>(null);
  const [text, setText] = useState("");
  const [err, setErr] = useState("");
  const [bump, setBump] = useState(0);

  // бегунок следует за плеером (≈ 15 раз в секунду — страница не перерисовывается на каждом кадре)
  useEffect(() => {
    let raf = 0;
    const tick = () => {
      const el = player.current;
      if (el) setT((old) => (Math.abs(el.currentTime - old) >= 0.066 ? el.currentTime : old));
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, []);
  const seek = useCallback((s: number) => { if (player.current) { player.current.currentTime = s; setT(s); } }, []);
  // пробел — играть/пауза, стрелки — ±1 с (Shift — ±0,1 с), когда курсор не в поле ввода
  useEffect(() => {
    const key = (e: KeyboardEvent) => {
      const el = player.current;
      if (!el || (e.target as HTMLElement).closest("input, textarea, button")) return;
      if (e.code === "Space") { e.preventDefault(); if (el.paused) el.play(); else el.pause(); }
      if (e.code === "ArrowLeft" || e.code === "ArrowRight") {
        e.preventDefault();
        seek(Math.max(0, el.currentTime + (e.code === "ArrowLeft" ? -1 : 1) * (e.shiftKey ? 0.1 : 1)));
      }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [seek]);

  if (full.error) return <Problem error={full.error} />;
  if (!full.data) return <p className="muted">Загружаю…</p>;
  const v = full.data.video;
  const src = full.data.versions.find((x) => x.url)?.url;
  const send = () => {
    const at = target ? target.from : t;
    api.commentAt(id, text, Math.round(at * 10) / 10, target).then(() => {
      setText(""); setTarget(null); setErr(""); setBump((b) => b + 1); tl.reload(); full.reload();
    }, (e: Error) => {
      // 24.11: при нагрузке (рендер) ответ не доходит («Load failed»), а правка уже записана — проверяем и не пугаем
      setErr("Студия отвечает медленно, проверяю, записалась ли правка…");
      setTimeout(() => { tl.reload(); full.reload(); setBump((b) => b + 1);
        setErr(`Если правки нет в списке ниже — нажми ещё раз (повтор не задублируется). (${e.message})`); }, 4000);
    });
  };
  const comments = full.data.feedback;
  return (
    <div className="review">
      <header className="rv-head">
        {/* 11.11 её решение п. 35: назад на ту же страницу; оценка и правки уже в Базе — там видны сразу */}
        <button type="button" className="btn rv-back" onClick={() => (history.length > 1 ? nav(-1) : nav("/"))}>← Назад</button>
        <Crumbs path={[{ to: v.format === "youtube" ? "/youtube" : "/videos", label: v.format === "youtube" ? "YouTube" : "Короткие ролики" }, { label: v.title }]} />
        <div className="title-row"><h1>{v.title}</h1><Help k="video.review" />
          <span className="small muted">{full.data.versions[0]?.version ?? ""}{v.judges?.total != null ? `, судьи ${v.judges.total}/100` : ""}</span>
          {v.style && <Link className="small" to={`/studio/style/${encodeURIComponent(v.style.id)}`} title="страница стиля: реф (оригинал), рецепт, ролики в этом стиле">стиль «{v.style.name}» → реф</Link>}
          <VideoMark id={id} mark={v.mark} file={v.final ?? null} title={v.title} /></div>
      </header>

      {v.review_status === "rejected" && <p className="status-fail" role="note"><strong>Проба отклонена.</strong> {v.review_note}</p>}

      <div className={`rv-top${landscape ? " rv-landscape" : ""}`}>
        <div className="rv-player">
          {src ? <video ref={player} src={src} controls playsInline preload="auto" poster={v.cover ? img(v.cover) : undefined}
            onLoadedMetadata={(e) => setLandscape(e.currentTarget.videoWidth > e.currentTarget.videoHeight)} />
            : <p className="small muted">Файл ролика ещё не связан.</p>}
          {src && <a className="btn vm-dl" href={src} download>⬇ Скачать ролик (MP4)</a>}  {/* t-download-buttons, 13.11 */}
        </div>

        <div className="rv-side">
          <WorkBar videoId={id} initial={{ work: v.work ?? null, unsent: v.unsent ?? [], claude_alive: v.work?.claude_alive ?? false }}
            bump={bump} onDone={() => { full.reload(); tl.reload(); }} />

          <ReelPackage videoId={id} />
          <CaptionBox videoId={id} onRebuilt={() => { full.reload(); tl.reload(); }} />

          <div className="rv-compose">
            <div className="title-row small">
              <strong>Правка</strong>
              {target ? (
                <span className="chip">к {target.label}, {tcShort(target.from)}–{tcShort(target.to)}
                  <button className="chip-x" onClick={() => setTarget(null)} aria-label="Убрать привязку">×</button></span>
              ) : <span className="chip">на {tc(t)}</span>}
              <Help k="video.compose" />
            </div>
            <VoiceTextarea rows={2} value={text} onValueChange={setText} aria-label="Текст правки"
              placeholder={target ? "Что сделать с этим местом? Например: заменить на грустный кадр" : "Что поправить в этом месте? Нажмите на вставку на таймлайне, чтобы привязать правку к ней"}
              onKeyDown={(e) => e.key === "Enter" && (e.metaKey || e.ctrlKey) && text.trim() && send()} />
            <div className="row">
              <button onClick={send} disabled={!text.trim()}>Отправить</button>
              <span className="small muted">Cmd+Enter. Правки копятся, в работу уходят кнопкой выше.</span>
              {err && <span className="small status-fail">{err}</span>}
            </div>
          </div>

          <Questions videoId={id} items={v.questions ?? []} onSeek={seek} onAnswered={() => { setBump((b) => b + 1); tl.reload(); }} />

          <div className="rv-comments">
            {(() => {
              const pending = comments.filter((c) => !c.trail || c.trail.status === "waiting" || c.trail.status === "working");
              const done = comments.filter((c) => c.trail && (c.trail.status === "applied" || c.trail.status === "rejected"));
              const sorted = [...pending, ...done];
              return <>
                <div className="title-row">
                  <span className="small">
                    <strong>Правки</strong>{" "}
                    {pending.length > 0
                      ? <span className="note-badge note-waiting" style={{marginLeft: 4}}>{pending.length} ждут</span>
                      : <span className="muted">{comments.length}</span>}
                  </span>
                  <Help k="video.comments" />
                </div>
                <ul className="comments">
                  {sorted.map((c) => {
                    const at = c.at ?? secs(c.timecode);
                    const status = c.trail?.status ?? "waiting";
                    return (
                      <li key={c.event} className={`note note-${status}`}>
                        {at != null ? <button className="small-btn seek-btn" onClick={() => seek(at)}>▶ {tcShort(at)}</button> : <span className="muted">весь</span>}
                        <span>{c.quote}{c.done && <span className="small muted"> → {c.done}</span>}
                          {c.trail && <NoteTrail tr={c.trail} />}</span>
                      </li>
                    );
                  })}
                </ul>
              </>;
            })()}
          </div>
        </div>
      </div>

      {tl.data && tl.data.duration ? (
        <TimelineView id={id} tl={tl.data} t={t} onSeek={seek} target={target} onTarget={setTarget} />
      ) : <p className="small muted">{tl.data ? "Таймлайн появится, когда у ролика будет файл." : "Собираю таймлайн…"}</p>}
      <InsertsPlan videoId={id} onSeek={seek} />
      {tl.data && !tl.data.has_plan && tl.data.duration && <p className="small muted">У этой версии нет плана: видны только кадры, без дорожек вставок.</p>}
    </div>
  );
}


// След правки (ревизия 16.11, Г1): она видит, что стало с каждой её правкой, без вопроса в чате
function NoteTrail({ tr }: { tr: NonNullable<import("../api").Comment["trail"]> }) {
  const closed = tr.status === "applied" || tr.status === "rejected";
  const steps = [
    { name: "получена", on: true },
    { name: "в работе", on: tr.status !== "waiting" },
    { name: tr.in_version ? `в «${tr.in_version}»` : "в черновике", on: !!tr.in_version && tr.status !== "waiting" },
    { name: tr.status === "rejected" ? "не сделана" : "сделана", on: closed },
  ];
  return (
    <span className={`trail ${tr.status}`}>
      {steps.map((s, i) => <span key={i} className={s.on ? "on" : ""}>{s.name}</span>)}
      {closed && tr.what && <span className="trail-what">{tr.what}</span>}
    </span>
  );
}
