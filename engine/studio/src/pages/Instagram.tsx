// «Instagram» (её решение 17.11: «охваты Instagram не должны быть в готовых, должна быть отдельная папка»): цифры рилсов из официального API.
import { useState } from "react";
import { api, type InstaReel } from "../api";
import { useLoad } from "../ui/useLoad";
import { FindingsList } from "./Findings";
import { CdChat } from "../ui/CdChat";
import { Collapse } from "../ui/Collapse";
import { DailyRecipe } from "../ui/DailyRecipe";

export default function Instagram() {
  const [card, setCard] = useState("");
  return (
    <div className="page" style={{ maxWidth: "none" }}>
      <h1>Instagram</h1>
      <ShootCards />
      <DailyRecipe />
      <div className="ig-content-grid">
        <div><details><summary>Идеи, сценарии и разборы</summary><FindingsList page="instagram" onAnswer={setCard} /></details></div>
        <CdChat card={card} onCardUsed={() => setCard("")} />
      </div>
      <InstaStats />
    </div>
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
  const sum = (k: "views" | "reach" | "saved") => data.reels.reduce((n: number, r: InstaReel) => n + (r[k] ?? 0), 0);
  const sk = data.reels.filter((r: InstaReel) => r.reels_skip_rate != null);
  const skip = sk.length ? sk.reduce((n: number, r: InstaReel) => n + (r.reels_skip_rate as number), 0) / sk.length : null;
  const pulled = data.reels[0]?.pulled ? new Date(data.reels[0].pulled).toLocaleString("ru", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) : "";
  return (
    <section className="ig-stats ig-bottom">
      <div className="rd-head">
        <strong>Охваты</strong>
        {data.reels.length > 0 && <span className="small">{data.reels.length} роликов · просмотры {f(sum("views"))} · охват {f(sum("reach"))} · сохранили {f(sum("saved"))} · пролистали за 3 с в среднем {skip == null ? "—" : `${Math.round(skip)} %`}</span>}
        <span className="small muted">{pulled ? `обновлено ${pulled}` : "ещё не забирали"}</span>
        <button type="button" className="small-btn" onClick={pull} disabled={!!busy}>{busy || "Обновить"}</button>
      </div>
      {data.reels.length > 0 && (
        <Collapse lines={0} className="ig-coll">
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
        </Collapse>
      )}
    </section>
  );
}

// «Перед съёмкой»: карточки из knowledge/cd/shoot/<дата>.json (данные, не код).
function ShootCards() {
  const { data } = useLoad(api.instaShoot, []);
  if (!data || !data.cards) return null;
  return (
    <details open>
      <summary><strong>{data.title}</strong> · {data.cards.length} карточек  · полный разбор: knowledge/research/2026-11-20-залетевшие-рефы-ниша.md</summary>
      <p className="small muted">{data.note}</p>
      {data.cards.map((c: any) => (
        <details key={c.n} className="small">
          <summary><strong>{c.n}. {c.title}</strong></summary>
          <div>Рефы: {c.refs.map((k: string) => { const r = data.refs[k]; return <span key={k}><a href={r.url} target="_blank" rel="noreferrer">{r.author}</a> ({r.views}) </span>; })}</div>
          <div><b>Хуки:</b><ol>{c.hooks.map((h: string) => <li key={h}>{h}</li>)}</ol></div>
          <div><b>Триггер:</b> {c.trigger}</div>
          <div><b>План кадров:</b><ul>{c.shots.map((h: string) => <li key={h}>{h}</li>)}</ul></div>
          <div><b>Избегать:</b><ul>{c.avoid.map((h: string) => <li key={h}>{h}</li>)}</ul></div>
        </details>
      ))}
    </details>
  );
}
