// «Тебе»: что ждёт её самой — черновики на просмотр, вопросы, файлы без ролика, застрявшие заказы.
import { useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

const KIND: Record<string, string> = { watch: "Посмотреть", answer: "Ответить", place: "Куда отнести", stuck: "Застряло" };

export default function ForYou() {
  const { data, error, reload } = useLoad(api.me);
  const vids = useLoad(api.videos);
  const [pick, setPick] = useState<Record<string, string>>({});
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <h1>Тебе</h1>
        <p>Всё, что ждёт тебя. Черновик пропадает отсюда, когда ты его откроешь.</p>
      </header>
      {data.tasks.length === 0 && <p className="muted">Пока ничего не ждёт.</p>}
      <ul className="list">
        {data.tasks.map((t) => (
          <li key={t.kind + t.key} className="row">
            <span className="small muted">{KIND[t.kind] ?? t.kind}</span>
            <span>{t.title}</span>
            {t.kind === "place" ? (
              <>
                <select value={pick[t.key] ?? ""} onChange={(e) => setPick({ ...pick, [t.key]: e.target.value })}>
                  <option value="">— ролик —</option>
                  {(vids.data ?? []).map((v: { id: string; title?: string }) => <option key={v.id} value={v.id}>{v.title ?? v.id}</option>)}
                </select>
                <button disabled={!pick[t.key]} onClick={() => api.mePlace(t.path!, pick[t.key]).then(reload)}>Отнести</button>
              </>
            ) : <Link to={t.link}>Открыть</Link>}
          </li>
        ))}
      </ul>
    </>
  );
}
