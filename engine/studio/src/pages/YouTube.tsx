import { VoiceTextarea } from "../ui/VoiceField";
// Вкладка YouTube (architecture/youtube-tab-v0.1.md): полка длинных роликов с монтажом, который нравится. Ссылка → скачать ≤ 720p и
// разобрать скриптами (0 токенов) → карточка с «штрихкодом монтажа» и цифрами → «Вывести приёмы» (агент на Sonnet по выжимкам).
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, img, type YtItem, type YtShelf } from "../api";
import { DownloadList } from "../ui/Downloads";
import { CAMERA, hm, mmss } from "../ui/format";
import { Help, Pencil } from "../ui/marks";
import { readingSummary } from "../ui/Reading";
import { Problem, useLoad } from "../ui/useLoad";
import { ScriptReview } from "../ui/ScriptReview";

const num = (x: number | null | undefined) => (x == null ? "—" : String(x).replace(".", ","));

// Камера одной строкой: доли планов с движением, по убыванию; панорамы в любую сторону — вместе; короткие и неопределённые не в счёт.
function cameraLine(c: Record<string, number>): string {
  const named: Record<string, number> = {};
  for (const [k, v] of Object.entries(c)) {
    if (k === "short" || k === "unknown" || !CAMERA[k]) continue;
    const label = k.startsWith("pan_") ? "панорама" : CAMERA[k];
    named[label] = (named[label] ?? 0) + v;
  }
  const total = Object.values(named).reduce((a, b) => a + b, 0);
  if (!total) return "";
  return Object.entries(named).sort((a, b) => b[1] - a[1]).slice(0, 3)
    .map(([k, v]) => `${k} ${Math.round((100 * v) / total)} %`).join(", ");
}

// Штрихкод монтажа: весь ролик — полоса плёнки, каждая склейка — штрих. Густо — быстрый монтаж, пусто — длинный план.
function Barcode({ cuts, label }: { cuts: number[]; label: string }) {
  return (
    <svg className="yt-barcode" viewBox="0 0 1000 24" preserveAspectRatio="none" role="img" aria-label={label}>
      {cuts.map((c, i) => <line key={i} x1={c * 1000} x2={c * 1000} y1="3" y2="21" />)}
    </svg>
  );
}

function Card({ it }: { it: YtItem }) {
  const [open, setOpen] = useState(false);
  const cam = cameraLine(it.camera);
  return (
    <li className="card yt-card">
      {it.playback_url ? <video className="yt-reference-player" src={it.playback_url} controls playsInline preload="none"
        poster={it.thumb ? img(it.thumb) : undefined} aria-label={`Референс: ${it.title ?? it.author}`} /> : <a className="yt-thumb" href={it.url} target="_blank" rel="noreferrer" aria-label={`Открыть на YouTube: ${it.title ?? it.url}`}>
        {it.thumb ? <img src={img(it.thumb)} alt="" loading="lazy" /> : <span className="small">нет обложки</span>}
        {it.duration != null && <span className="yt-len">{mmss(it.duration)}</span>}
      </a>}
      <div className="yt-body">
        <a className="yt-title" href={it.url} target="_blank" rel="noreferrer">{it.title ?? it.url}</a>
        <span className="small muted">{it.author}</span>
        {it.analyzed ? (
          <>
            <Barcode cuts={it.cuts} label={`${it.shots} визуальных изменений на ${mmss(it.duration)}`} />
            <div className="facts">
              <span>{it.shots} визуальных изменений</span>
              <span>план в среднем {num(it.avg_shot)} с, чаще {num(it.median_shot)} с</span>
              {it.face_share != null && <span>лицо ≈ {Math.round(it.face_share * 100)} % времени</span>}
              {cam && <span>камера: {cam}</span>}
              {!it.subtitles && <span>без субтитров</span>}
            </div>
            {it.reading && <p className="small muted">{readingSummary(it.reading)}</p>}
            {it.frames.length > 0 && (
              <button className="link-btn small yt-more" aria-expanded={open} onClick={() => setOpen(!open)}>
                {open ? "Скрыть кадры" : "Кадры планов"}
              </button>
            )}
          </>
        ) : (
          <span className="small">скачан, разбор ещё не готов</span>
        )}
      </div>
      {open && (
        <ol className="yt-frames">
          {it.frames.map((f) => (
            <li key={f.n}><img src={img(f.keyframe)} alt={`План ${f.n}`} loading="lazy" /><span className="no">{mmss(f.t_from)}</span></li>
          ))}
        </ol>
      )}
    </li>
  );
}

function AddLinks({ onDone }: { onDone: () => void }) {
  const [text, setText] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const urls = text.split(/\s+/).filter((u) => u.startsWith("http"));
  const send = () => {
    setMsg(null);
    api.addYoutube(urls).then(
      (r) => { setMsg({ ok: true, text: `В очереди: ${r.count}. Разбор длинного ролика — около 7 минут на 10 минут видео.` }); setText(""); onDone(); },
      (e: Error) => setMsg({ ok: false, text: e.message }),
    );
  };
  return (
    <section className="card add-refs">
      <div className="title-row"><h3>Добавить ролики</h3><Help k="yt.add" /></div>
      <VoiceTextarea rows={2} value={text} onValueChange={setText}
        placeholder="https://www.youtube.com/watch?v=…   по одной ссылке в строке" aria-label="Ссылки на ролики YouTube" />
      <div className="row">
        <button onClick={send} disabled={urls.length === 0}>Скачать и разобрать{urls.length > 1 ? ` (${urls.length})` : ""}</button>
        {msg && <span className={`small ${msg.ok ? "status-ok" : "status-fail"}`} role={msg.ok ? "status" : "alert"}>{msg.text}</span>}
      </div>
    </section>
  );
}

function Patterns({ data, onDone }: { data: YtShelf; onDone: () => void }) {
  const [err, setErr] = useState<string | null>(null);
  const ready = data.items.filter((i) => i.analyzed).length;
  const w = data.work;
  const busy = w && w.stage !== "done" && w.stage !== "failed";
  return (
    <section className="card add-refs">
      <div className="title-row"><h3>Приёмы монтажа</h3><Help k="yt.patterns" /></div>
      {busy ? (
        <p className="small"><Pencil>{w.stage_name}</Pencil>, роликов в заказе: {w.items}{w.eta ? `, готово примерно к ${hm(w.eta)}` : ""}.
          {!w.claude_alive && " Claude сейчас не на связи: заказ возьмёт, когда откроется чат."}</p>
      ) : (
        <p className="small muted">
          {w?.stage === "done" ? `Прошлый раз выведено ${hm(w.updated ?? w.requested)}: приёмы ждут вас в «Базе» на утверждение. ` : ""}
          Claude прочитает цифры и кадры разобранных роликов{ready ? ` (сейчас их ${ready})` : ""} и предложит приёмы.
          Около 10–30 центов за ролик.
        </p>
      )}
      <div className="row">
        <button disabled={!ready || !!busy} onClick={() => { setErr(null); api.youtubePatterns().then(onDone, (e: Error) => setErr(e.message)); }}>
          Вывести приёмы</button>
        {err && <span className="small status-fail" role="alert">{err}</span>}
      </div>
    </section>
  );
}

export default function YouTube() {
  const { data, error, reload } = useLoad(api.youtube);
  const busy = (data?.downloads.length ?? 0) > 0 || data?.items.some((i) => !i.analyzed);
  useEffect(() => {
    if (!busy) return;
    const t = setInterval(reload, 5000);
    return () => clearInterval(t);
  }, [busy, reload]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;

  return (
    <>
      <header className="page-head">
        <div className="title-row"><h1>YouTube</h1><Help k="yt.page" /></div>
        <p className="wide">Наши YouTube-проекты: оригинал, на который ориентируемся, и результат рядом. Ниже — библиотека референсов.</p>
      </header>
      {(data.projects ?? []).map(({video, reference}) => <section className="card yt-project" key={video.id}>
        <h2>{video.title}</h2>
        <ScriptReview videoId={video.id}/>
        <div className="yt-comparison">
          <div>
            <h3>Оригинал</h3>
            {reference?.playback_url ? <video src={reference.playback_url} controls playsInline preload="metadata"
              poster={reference.thumb ? img(reference.thumb) : undefined} aria-label="Оригинал ролика про миллионеров" /> : <p>Локальный оригинал пока не привязан.</p>}
            {reference && <p className="small"><a href={reference.url} target="_blank" rel="noreferrer">{reference.title ?? reference.author} — открыть на YouTube</a></p>}
          </div>
          <div>
            <h3>Наша проба {video.review_status === "rejected" && <span className="status-fail small">— отклонена</span>}</h3>
            {video.file ? <video src={video.file} controls playsInline preload="metadata" poster={video.cover ? img(video.cover) : undefined}
              aria-label={video.review_status === "rejected" ? "Наша отклонённая проба" : "Наша монтажная проба"} /> : <p>Пробы ещё нет.</p>}
            <p className="small">{video.review_note || video.last_version}</p>
            <Link className="small" to={`/video/${encodeURIComponent(video.id)}`}>Сценарий, версии и правки</Link>
          </div>
        </div>
        <p className="small muted">Сначала проверяем короткий фрагмент монтажа по референсу. Длительность следующей пробы согласуем отдельно.</p>
      </section>)}
      <h2>Референсы</h2>
      <div className="yt-top">
        <AddLinks onDone={reload} />
        <Patterns data={data} onDone={reload} />
      </div>
      <DownloadList items={data.downloads} retry={(u) => api.addYoutube([u]).then(reload)} />
      {data.items.length === 0 ? (
        <p className="empty-state small muted">Полка пуста. Вставьте ссылку на ролик выше — через несколько минут он появится здесь с разбором.</p>
      ) : (
        <ul className="yt-list">{data.items.map((it) => <Card key={it.ref} it={it} />)}</ul>
      )}
    </>
  );
}
