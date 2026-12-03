// Выкладка: что вышло и стоит по всем сетям (t-publish-calendar, 24.11)
import { api, type PublishedEntry, type ScheduledPost } from "../api";
import { useLoad } from "../ui/useLoad";

const NET_LABEL: Record<string, string> = {
  instagram: "IG", tiktok: "TT", youtube: "YT", facebook: "FB", linkedin: "LI", vk: "ВК",
};

function NetBadges({ nets }: { nets: string[] }) {
  return (
    <span style={{ display: "inline-flex", gap: 3 }}>
      {nets.map((n) => (
        <span key={n} className="small" style={{ background: "var(--accent-soft, #f0f0f0)", borderRadius: 3, padding: "0 4px" }}>
          {NET_LABEL[n] ?? n}
        </span>
      ))}
    </span>
  );
}

function fmt(iso: string) {
  const d = new Date(iso.includes("T") ? iso : iso + "T00:00:00");
  return d.toLocaleString("ru", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }).replace(",", "");
}

export default function Publishing() {
  const { data, error, reload } = useLoad(api.publishing);

  if (error) return <div className="page"><h1>Выкладка</h1><div className="empty-state">{error}</div></div>;
  if (!data) return <div className="page"><h1>Выкладка</h1><div className="empty-state">Загружаю…</div></div>;

  const { published, scheduled } = data;
  const fetched = scheduled.fetched ? fmt(scheduled.fetched) : "—";
  const pending = scheduled.posts.filter((p: ScheduledPost) => p.status === "PENDING" && !p.draft);
  const draft = scheduled.posts.filter((p: ScheduledPost) => p.draft);

  return (
    <div className="page" style={{ maxWidth: "none" }}>
      <h1>Выкладка</h1>

      <section>
        <div className="rd-head">
          <strong>Расписание Metricool</strong>
          <span className="small muted">кэш от {fetched}</span>
          <button type="button" className="small-btn" onClick={reload}>Обновить</button>
        </div>
        <p className="small muted" style={{ margin: "4px 0 8px" }}>
          Запланировано: {pending.length} · черновики: {draft.length} · часовой пояс: {scheduled.timezone ?? "Asia/Saigon"}
        </p>
        {pending.length > 0 ? (
          <table className="ig-table small">
            <thead>
              <tr><th>Дата и время</th><th>Текст</th><th>Сети</th><th>Тип</th></tr>
            </thead>
            <tbody>
              {pending.map((p: ScheduledPost) => (
                <tr key={p.id}>
                  <td style={{ whiteSpace: "nowrap" }}>{fmt(p.date)}</td>
                  <td style={{ maxWidth: 320 }}>{p.text.slice(0, 90)}{p.text.length > 90 ? "…" : ""}</td>
                  <td><NetBadges nets={p.networks} /></td>
                  <td className="small muted">{p.type}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="empty-state small">Нет запланированных постов в кэше. Нажмите «Обновить» для обновления данных.</div>
        )}
      </section>

      <section style={{ marginTop: 24 }}>
        <div className="rd-head">
          <strong>Опубликовано</strong>
          <span className="small muted">{published.length} роликов</span>
        </div>
        {published.length > 0 ? (
          <table className="ig-table small">
            <thead>
              <tr><th>Дата</th><th>Текст (начало)</th><th>Сети</th></tr>
            </thead>
            <tbody>
              {published.map((p: PublishedEntry, i: number) => (
                <tr key={i}>
                  <td style={{ whiteSpace: "nowrap" }}>{p.date}</td>
                  <td style={{ maxWidth: 400 }}>{p.text.slice(0, 100)}{p.text.length > 100 ? "…" : ""}</td>
                  <td><NetBadges nets={p.nets} /></td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="empty-state small">Нет записей в published.jsonl</div>
        )}
      </section>

      <section style={{ marginTop: 24 }}>
        <div className="rd-head"><strong>ВКонтакте (Postmypost)</strong></div>
        <div className="small muted" style={{ marginTop: 4 }}>
          Управление расписанием ВКонтакте — через Postmypost (отдельный сервис, API не подключён).
        </div>
      </section>
    </div>
  );
}
