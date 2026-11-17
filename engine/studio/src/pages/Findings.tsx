// «Выводы» (её решение 17.11: «записывать все выводы в студии на отдельной странице карточками»): итоги исследований,
// разборов и замеров. Данные knowledge/findings.json, новые сверху. Вопрос ей — внизу карточки.
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";

// 17.11 её слова: «давай не "выводы" а "инстаграм"» — карточки живут на странице Instagram
export function FindingsList({ onAnswer, page }: { onAnswer?: (title: string) => void; page: string }) {
  const { data, error } = useLoad(api.findings);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <div className="pm" style={{ padding: 0 }}>
      {data.items.filter((f) => (f.page ?? "plan") === page).length === 0 && <p className="muted">Пока пусто — первое исследование появится здесь.</p>}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(340px, 1fr))", gap: 14, marginTop: 16 }}>
        {data.items.filter((f) => (f.page ?? "plan") === page).map((f) => (
          <article key={f.id} className="pm-card" style={{ margin: 0 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, opacity: 0.7 }}>
              <span>{f.kind}</span><span>{f.date.split("-").reverse().slice(0, 2).join(".")}</span>
            </div>
            <h3 style={{ margin: "6px 0 8px", fontSize: 16 }}>{f.title}</h3>
            <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13, lineHeight: 1.45 }}>{([] as string[]).concat(f.points ?? []).map((p) => <li key={p}>{p.startsWith("Ссылка: ") ? <a href={p.slice(8)} target="_blank" rel="noreferrer">открыть ролик ↗</a> : p}</li>)}</ul>
            {f.take && ([] as string[]).concat(f.take).length > 0 && <>
              <b style={{ display: "block", marginTop: 10, fontSize: 13 }}>Берём себе</b>
              <ul style={{ margin: 0, paddingLeft: 18, fontSize: 13 }}>{([] as string[]).concat(f.take).map((p) => <li key={p}>{p}</li>)}</ul></>}
            {f.odds && <p style={{ fontSize: 12, opacity: 0.75, margin: "8px 0 0" }}>{f.odds}</p>}
            {f.ask && <p style={{ fontSize: 13, margin: "10px 0 0", padding: "8px 10px", borderRadius: 8, background: "rgba(255,200,80,.12)" }}>❓ {f.ask}
              {onAnswer && <button onClick={() => onAnswer(f.title)} style={{ display: "block", marginTop: 6 }}>Ответить</button>}</p>}
          </article>
        ))}
      </div>
    </div>
  );
}
