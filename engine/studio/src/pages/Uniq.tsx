// «Уникализация» (её ответ 16.11): 1 ролик → версии под Instagram / TikTok / Shorts рядом. Делает tools/uniq_variants.py,
// данные knowledge/uniq.json. Рычаги: свой хук-заголовок, шрифт и высота подписей, наезды; без зеркала и ускорения.
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";

export default function Uniq() {
  const { data, error } = useLoad(api.uniq);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <div className="pm">
      <section className="pm-goal">
        <span className="pm-chip">Уникализация</span>
        <h1>Один ролик, три версии под площадки</h1>
        <p style={{ color: "#cfcfcf", fontSize: 14, margin: "8px 0 0" }}>
          Меняем то, что площадки считают адаптацией: хук первых секунд, шрифт и высоту подписей под интерфейс площадки, наезды камеры.
          Зеркало, ускорение и шум не используем: площадки их ловят как обход.</p>
      </section>
      {data.videos.length === 0 && <p className="muted">Пока ни одного ролика — Claude прогонит хорошие.</p>}
      {data.videos.map((v) => (
        <section key={v.name} style={{ marginTop: 18 }}>
          <h2 className="pm-h">{v.name}</h2>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(260px, 1fr))", gap: 14 }}>
            {v.variants.map((x) => (
              <figure key={x.id} className="pm-card" style={{ margin: 0 }}>
                <b>{x.platform}</b>
                {x.url ? <video src={x.url} controls preload="metadata" playsInline style={{ width: "100%", borderRadius: 10, marginTop: 8, background: "#000" }} />
                  : <p className="muted">файла пока нет: Claude ещё не собрал эту версию</p>}
                <figcaption style={{ fontSize: 13, marginTop: 6 }}>{x.changed.join(" · ")}</figcaption>
              </figure>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
