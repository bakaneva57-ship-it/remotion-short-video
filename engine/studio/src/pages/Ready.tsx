// «Готовые» (ревизия 16.11): ролик выходит за дверь — чистовик скачать, описание под площадку скопировать.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, img } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const MARK: Record<string, string> = { best: "Лучший", good: "Хороший", ok: "Нормальный" };
// цвета карточек (16.11): её метки, смысл задаёт она сама
const COLORS: [string, string][] = [["", "без цвета"], ["green", "зелёный"], ["yellow", "жёлтый"], ["red", "красный"], ["blue", "синий"], ["purple", "фиолетовый"]];

export default function Ready() {
  const { data, error } = useLoad(api.shipped);
  const [tab, setTab] = useState<Record<string, string>>({});
  const [copied, setCopied] = useState("");
  const [colors, setColors] = useState<Record<string, string>>({});
  const [pub, setPub] = useState<Record<string, { date: string; posted: string }>>({});
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const plats = Object.entries(data.platforms);
  const copy = (key: string, text: string) => navigator.clipboard.writeText(text).then(() => { setCopied(key); setTimeout(() => setCopied(""), 2000); });
  const today = new Date().toLocaleDateString("sv-SE");
  const pubOf = (v: (typeof data.videos)[number]) => pub[v.id] ?? { date: v.plan_date ?? "", posted: v.posted ?? "" };
  const setPubFor = (id: string, p: { date: string; posted: string }) => { setPub((o) => ({ ...o, [id]: p })); api.shippedPublish(id, p.date, p.posted).catch(() => alert("Не сохранилось — скажите Claude")); };
  const days = Array.from({ length: 14 }, (_, i) => { const d = new Date(); d.setDate(d.getDate() - 3 + i); return d.toLocaleDateString("sv-SE"); });
  const onDay = (day: string) => data.videos.filter((v) => { const p = pubOf(v); return (p.posted || p.date) === day; });
  const noText = data.videos.filter((v) => !Object.keys(v.captions).length).length;
  return (
    <>
      <header className="page-head">
        <h1>Готовые</h1>
        <p>{data.videos.length} роликов с чистовиком и вашей оценкой. Скачайте файл и скопируйте описание под нужную площадку.
          {noText ? ` Без описания пока: ${noText} — Claude допишет.` : ""}
          {" "}<Link to="/videos">Все ролики: черновики, на правках, убранные →</Link></p>
      </header>
      <section className="cal">
        <h2 style={{ fontSize: 15, margin: "0 0 8px" }}>Календарь публикаций · выложено {data.videos.filter((v) => pubOf(v).posted).length} из {data.videos.length}</h2>
        <div style={{ display: "grid", gridTemplateColumns: "repeat(7, 1fr)", gap: 6 }}>
          {days.map((day) => (
            <div key={day} style={{ border: "1px solid var(--line, #ccd)", borderRadius: 8, padding: 6, minHeight: 64, fontSize: 12,
              background: day === today ? "rgba(120,200,120,.12)" : undefined }}>
              <b>{new Date(day).toLocaleDateString("ru-RU", { weekday: "short", day: "numeric", month: "numeric" })}</b>
              {onDay(day).map((v) => <div key={v.id} style={{ marginTop: 4 }}>{pubOf(v).posted ? "✅" : "⏳"} {v.title}</div>)}
            </div>
          ))}
        </div>
      </section>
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
                  <input type="date" title="когда выложить" value={pubOf(v).date} onChange={(e) => setPubFor(v.id, { ...pubOf(v), date: e.target.value })} />
                  {pubOf(v).posted
                    ? <button type="button" className="small-btn on" title="снять отметку" onClick={() => setPubFor(v.id, { ...pubOf(v), posted: "" })}>✅ выложила {pubOf(v).posted.split("-").reverse().slice(0, 2).join(".")}</button>
                    : <button type="button" className="small-btn" onClick={() => setPubFor(v.id, { ...pubOf(v), posted: today })}>Выложила</button>}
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
