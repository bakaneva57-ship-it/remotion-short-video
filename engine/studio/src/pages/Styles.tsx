// «Стили»: сразу список её стилей, без этажа «движки» (решение 11.11, rules/studio-ui.md п. 25, 31). Стиль открывается своей страницей.
import { Link } from "react-router-dom";
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

export default function Styles() {
  const { data, error } = useLoad(api.styles);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return (
    <>
      <header className="page-head">
        <h1>Стили</h1>
        <p>Стили, в которых собираются ваши ролики. В стиле — его правила, ролики в нём и что умеем.</p>
      </header>
      <ul className="styles-list">
        {data.map((s) => (
          <li key={s.id}><Link to={`/studio/style/${encodeURIComponent(s.id)}`}>{s.name}</Link></li>
        ))}
      </ul>
    </>
  );
}
