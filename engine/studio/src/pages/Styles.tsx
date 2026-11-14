// «Стили»: карточки её стилей с обложкой (кадр последнего ролика или рефа) и карандашом «переименовать» прямо здесь
// (её просьба 12.11, t-styles-cards-edit: «чтобы там у них стояли обложки, и я могла бы поменять название стиля»).
// Новое имя пишется в Базу (style.renamed) — все страницы берут имя оттуда, поэтому обновляется везде.
import { Link } from "react-router-dom";
import { api, img } from "../api";
import { StyleName } from "../ui/StyleName";
import { Problem, useLoad } from "../ui/useLoad";

export default function Styles() {
  const { data, error, reload } = useLoad(api.styles);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const list = [...data].sort((a, b) => Number(!!b.cover) - Number(!!a.cover) || (b.videos ?? 0) - (a.videos ?? 0));
  return (
    <>
      <header className="page-head">
        <h1>Стили</h1>
        <p>Стили, в которых собираются ваши ролики. Нажмите на обложку, чтобы открыть стиль, на ✎ — чтобы переименовать, на «цвет» — чтобы выбрать цвет.</p>
      </header>
      <ul className="style-cards">
        {list.map((s) => {
          const to = `/studio/style/${encodeURIComponent(s.id)}`;
          return (
            <li key={s.id} style={s.color ? { borderLeft: `6px solid ${s.color}` } : undefined}>
              <Link to={to} className="sc-cover" aria-label={`Открыть «${s.name}»`}>
                {s.cover ? <img src={img(s.cover)} alt="" loading="lazy" /> : <span className="small muted">нет кадра</span>}
              </Link>
              <StyleName id={s.id} name={s.name} onRenamed={reload}><Link to={to}>{s.name}</Link></StyleName>
              <label className="small muted" title="Цвет стиля — виден на карточке">цвет{" "}
                <input type="color" defaultValue={s.color ?? "#cccccc"} aria-label={`Цвет стиля «${s.name}»`}
                  onBlur={(e) => { const c = e.currentTarget.value; if (c !== (s.color ?? "#cccccc")) api.colorStyle(s.id, c).then(reload); }} /></label>
              <span className="small muted">{s.videos ? `роликов: ${s.videos}` : "роликов нет"}</span>
            </li>
          );
        })}
      </ul>
    </>
  );
}
