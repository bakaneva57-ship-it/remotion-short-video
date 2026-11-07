// Загрузки по ссылкам: состояние каждой (в очереди, качается, готово, ошибка) и «Повторить» при ошибке. Стиль и вкладка YouTube.
import { img, type Download } from "../api";
import { Help } from "./marks";

export function DownloadList({ items, retry, done }: { items: Download[]; retry: (url: string) => void; done?: string }) {
  if (items.length === 0) return null;
  return (
    <div className="downloads">
      <div className="title-row"><span className="small muted">Загрузки</span><Help k="style.downloads" /></div>
      <ul>
        {items.map((d) => (
          <li key={d.url} className={`dl ${d.state === "ошибка" ? "fail" : d.state === "готово" ? "ok" : "busy"}`}>
            <span className="frame mini">{d.keyframe && <img src={img(d.keyframe)} alt="" />}</span>
            <span className="dl-body">
              <a href={d.url} target="_blank" rel="noreferrer" className="small clip">{d.url.replace(/^https?:\/\/(www\.)?/, "")}</a>
              <span className="small">{d.state}{d.state === "готово" && d.shots && done ? `: ${d.shots} склеек — ${done}` : ""}</span>
              {d.error && <span className="small muted clip" title={d.error}>{d.error.replace("не скачалось: ", "")}</span>}
            </span>
            {d.state === "ошибка" && <button className="small-btn" onClick={() => retry(d.url)}>Повторить</button>}
          </li>
        ))}
      </ul>
    </div>
  );
}
