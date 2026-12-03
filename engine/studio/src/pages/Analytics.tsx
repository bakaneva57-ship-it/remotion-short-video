import { useLoad } from "../ui/useLoad";
import { api } from "../api";

type Top3Item = { title: string; url: string; views: number | null; interactions: number | null; date?: string };
type NetData = {
  name: string; source: string;
  posts: number | null; views: number | null; interactions: number | null;
  note?: string; top3: Top3Item[];
};
type WeekData = {
  start: string; end: string; measured_at: string | null;
  networks: Record<string, NetData>;
};

const NET_ORDER = ["instagram", "tiktok", "youtube", "facebook", "linkedin", "vk", "threads"];

function fmt(n: number | null | undefined): string {
  if (n == null) return "—";
  return n.toLocaleString("ru-RU");
}

function dateLabel(iso: string) {
  return iso.split("-").reverse().slice(0, 2).join(".");
}

function WeekCard({ week }: { week: WeekData }) {
  const start = dateLabel(week.start);
  const end = dateLabel(week.end);
  const measured = week.measured_at ? week.measured_at.slice(0, 16).replace("T", " ") : null;

  const totalViews = NET_ORDER.reduce((s, k) => {
    const v = week.networks[k]?.views;
    return s + (typeof v === "number" ? v : 0);
  }, 0);

  return (
    <section className="digest-issue" aria-labelledby={`week-${week.end}`}>
      <header style={{ marginBottom: 8 }}>
        <h2 id={`week-${week.end}`} style={{ margin: 0 }}>{start} — {end}</h2>
        <div className="small muted">
          {measured ? `Замер ${measured}` : "Дата замера не указана"}
          {totalViews > 0 && ` · Итого охват/просмотры: ${fmt(totalViews)}`}
        </div>
      </header>

      <table style={{ width: "100%", borderCollapse: "collapse", fontSize: "0.9em", marginBottom: 16 }}>
        <thead>
          <tr style={{ borderBottom: "1px solid var(--line, #ddd)" }}>
            <th style={{ textAlign: "left", padding: "4px 8px 4px 0" }}>Сеть</th>
            <th style={{ textAlign: "right", padding: "4px 8px" }}>Публикаций</th>
            <th style={{ textAlign: "right", padding: "4px 8px" }}>Охват/просмотры</th>
            <th style={{ textAlign: "right", padding: "4px 0 4px 8px" }}>Целевые действия</th>
          </tr>
        </thead>
        <tbody>
          {NET_ORDER.map((key) => {
            const net = week.networks[key];
            if (!net) return null;
            return (
              <tr key={key} style={{ borderBottom: "1px solid var(--line, #eee)" }}>
                <td style={{ padding: "4px 8px 4px 0", fontWeight: 500 }}>{net.name}</td>
                <td style={{ textAlign: "right", padding: "4px 8px" }}>{fmt(net.posts)}</td>
                <td style={{ textAlign: "right", padding: "4px 8px" }}>{fmt(net.views)}</td>
                <td style={{ textAlign: "right", padding: "4px 0 4px 8px" }}>{fmt(net.interactions)}</td>
              </tr>
            );
          })}
        </tbody>
      </table>

      {NET_ORDER.map((key) => {
        const net = week.networks[key];
        if (!net?.top3?.length) return null;
        return (
          <details key={key} style={{ marginBottom: 8 }}>
            <summary style={{ cursor: "pointer", fontWeight: 500 }}>
              {net.name} — топ-3
            </summary>
            <ol style={{ margin: "8px 0 0 0", paddingLeft: 20 }}>
              {net.top3.map((item, i) => (
                <li key={i} style={{ marginBottom: 4 }}>
                  {item.url
                    ? <a href={item.url} target="_blank" rel="noreferrer">{item.title || "(без текста)"}</a>
                    : (item.title || "(без текста)")}
                  <span className="small muted">
                    {item.date ? ` · ${dateLabel(item.date)}` : ""}
                    {item.views != null ? ` · ${fmt(item.views)} просм.` : ""}
                    {item.interactions != null ? ` · ${fmt(item.interactions)} действий` : ""}
                  </span>
                </li>
              ))}
            </ol>
          </details>
        );
      })}
    </section>
  );
}

export default function Analytics() {
  const { data, error, reload } = useLoad(api.analytics);
  const weeks: WeekData[] = data?.weeks ?? [];

  return (
    <div className="digest-page">
      <h1>Аналитика</h1>
      <p className="small muted" style={{ marginBottom: 16 }}>
        Охваты и целевые действия по сетям за каждую неделю. Данные собираются скриптом{" "}
        <code>tools/weekly_analytics.py</code> по воскресеньям.
      </p>
      <p className="small muted" style={{ marginBottom: 16 }}>
        <b>Целевые действия:</b> Instagram — лайки + комментарии + сохранения + репосты; TikTok и YouTube — только
        лайки; Facebook — реакции и клики из Metricool. Числа между сетями напрямую не сравнивать.
      </p>

      {error && (
        <p role="alert">
          Аналитика не загрузилась.{" "}
          <button type="button" className="kit-link" onClick={reload}>Повторить</button>
        </p>
      )}

      {!error && weeks.length === 0 && data && (
        <p className="muted">Данных ещё нет. Запусти <code>tools/weekly_analytics.py</code>.</p>
      )}

      {!error && !data && <p className="muted">Загружаю…</p>}

      {weeks.map((w) => <WeekCard key={w.end} week={w} />)}
    </div>
  );
}
