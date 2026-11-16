// «Готовые» (ревизия 16.11): ролик выходит за дверь — чистовик скачать, описание под площадку скопировать.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api, img } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const MARK: Record<string, string> = { best: "Лучший", good: "Хороший", ok: "Нормальный" };

export default function Ready() {
  const { data, error } = useLoad(api.shipped);
  const [tab, setTab] = useState<Record<string, string>>({});
  const [copied, setCopied] = useState("");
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
      <ul className="rd-list">
        {data.videos.map((v) => {
          const have = plats.filter(([k]) => v.captions[k]);
          const cur = tab[v.id] && v.captions[tab[v.id]] ? tab[v.id] : have[0]?.[0];
          return (
            <li key={v.id} className="rd-item">
              {v.cover ? <img className="rd-cover" src={img(v.cover)} alt="" /> : <span className="rd-cover" />}
              <div className="rd-main">
                <div className="rd-head">
                  <Link to={`/video/${encodeURIComponent(v.id)}`}><strong>{v.title}</strong></Link>
                  <span className={`vid-state s2`}>{MARK[v.mark] ?? v.mark}</span>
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
