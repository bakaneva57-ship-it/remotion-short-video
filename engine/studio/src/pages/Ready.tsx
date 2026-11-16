// «Готовые» (ревизия 16.11): ролик выходит за дверь — чистовик скачать, описание под площадку скопировать.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, img, type InstaReel } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const MARK: Record<string, string> = { best: "Лучший", good: "Хороший", ok: "Нормальный" };
// цвета карточек (16.11): её метки, смысл задаёт она сама
const COLORS: [string, string][] = [["", "без цвета"], ["green", "зелёный"], ["yellow", "жёлтый"], ["red", "красный"], ["blue", "синий"], ["purple", "фиолетовый"]];

export default function Ready() {
  const { data, error } = useLoad(api.shipped);
  const [tab, setTab] = useState<Record<string, string>>({});
  const [copied, setCopied] = useState("");
  const [colors, setColors] = useState<Record<string, string>>({});
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const plats = Object.entries(data.platforms);
  const copy = (key: string, text: string) => navigator.clipboard.writeText(text).then(() => { setCopied(key); setTimeout(() => setCopied(""), 2000); });
  const noText = data.videos.filter((v) => !Object.keys(v.captions).length).length;
  return (
    <>
      <header className="page-head">
        <h1>Готовые</h1>
        <p>{data.videos.length} роликов с чистовиком и вашей оценкой. Скачайте файл и скопируйте описание под нужную площадку.
          {noText ? ` Без описания пока: ${noText} — Claude допишет.` : ""}</p>
      </header>
      <InstaStats />
      <ul className="rd-list">
        {data.videos.map((v) => {
          const have = plats.filter(([k]) => v.captions[k]);
          const cur = tab[v.id] && v.captions[tab[v.id]] ? tab[v.id] : have[0]?.[0];
          const color = colors[v.id] ?? v.color ?? "";
          const paint = (c: string) => { setColors({ ...colors, [v.id]: c }); api.shippedColor(v.id, c).catch(() => setColors({ ...colors, [v.id]: color })); };
          return (
            <li key={v.id} className={`rd-item${color ? ` rd-c-${color}` : ""}`}>
              {v.cover ? <img className="rd-cover" src={img(v.cover)} alt="" /> : <span className="rd-cover" />}
              <div className="rd-main">
                <div className="rd-head">
                  <Link to={`/video/${encodeURIComponent(v.id)}`}><strong>{v.title}</strong></Link>
                  <span className={`vid-state s2`}>{MARK[v.mark] ?? v.mark}</span>
                  <span className="rd-colors">
                    {COLORS.map(([c, name]) => <button key={c || "none"} type="button" title={name} aria-label={name}
                      className={`rd-dot rd-dot-${c || "none"}${color === c ? " on" : ""}`} onClick={() => paint(c)} />)}
                  </span>
                  <a className="btn vm-dl" href={v.final} download>⬇ чистовик</a>
                </div>
                {have.length ? (
                  <>
                    <div className="rd-tabs">
                      {have.map(([k, name]) => <button key={k} type="button" className={`small-btn ${cur === k ? "on" : ""}`} onClick={() => setTab({ ...tab, [v.id]: k })}>{name}</button>)}
                      {cur && <button type="button" className="small-btn rd-copy" onClick={() => copy(v.id + cur, v.captions[cur])}>{copied === v.id + cur ? "Скопировано" : "Скопировать"}</button>}
                    </div>
                    {cur && <p className="rd-text small">{v.captions[cur]}</p>}
                  </>
                ) : <p className="small muted">Описания ещё нет.</p>}
              </div>
            </li>
          );
        })}
      </ul>
    </>
  );
}

// Охваты Instagram (16.11): цифры своих рилсов из официального API; «пролистали» — доля ушедших за первые 3 с.
function InstaStats() {
  const [n, setN] = useState(0);
  const { data } = useLoad(api.insta, [n]);
  const [busy, setBusy] = useState("");
  if (!data) return null;
  const pull = () => { setBusy("Забираю…"); api.instaPull().then(() => { setBusy(""); setN(n + 1); }, (e) => setBusy(String(e))); };
  const f = (x?: number) => (x == null ? "—" : x.toLocaleString("ru"));
  const sec = (ms?: number) => (ms == null ? "—" : `${(ms / 1000).toFixed(1)} с`);
  const pulled = data.reels[0]?.pulled ? new Date(data.reels[0].pulled).toLocaleString("ru", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "";
  return (
    <section className="ig-stats">
      <div className="rd-head">
        <strong>Охваты Instagram</strong>
        <span className="small muted">{pulled ? `обновлено ${pulled}` : "ещё не забирали"}</span>
        <button type="button" className="small-btn" onClick={pull} disabled={!!busy}>{busy || "Обновить"}</button>
      </div>
      {data.reels.length > 0 && (
        <table className="ig-table small">
          <thead><tr><th>Дата</th><th>Ролик</th><th>Просмотры</th><th>Охват</th><th>Сохранили</th><th>Репосты</th><th>Лайки</th><th>Ср. время</th><th>Пролистали за 3 с</th></tr></thead>
          <tbody>
            {data.reels.map((r: InstaReel) => (
              <tr key={r.id}>
                <td>{r.posted?.slice(0, 10)}</td>
                <td><a href={r.permalink} target="_blank" rel="noreferrer">{r.caption || "рилс"}</a></td>
                <td>{f(r.views)}</td><td>{f(r.reach)}</td><td>{f(r.saved)}</td><td>{f(r.shares)}</td><td>{f(r.likes)}</td>
                <td>{sec(r.ig_reels_avg_watch_time)}</td>
                <td className={r.reels_skip_rate != null && r.reels_skip_rate > 50 ? "ig-bad" : ""}>{r.reels_skip_rate == null ? "—" : `${Math.round(r.reels_skip_rate)} %`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
