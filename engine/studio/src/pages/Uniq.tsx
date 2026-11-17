// «Уникализация» (её правка 17.11: «зачем разные версии инст/ютуб/тик ток… бэкэнд не показывай… вот это оригинальный ролик, а вот 3 версии
// уникализированные, вот таким параметрам они подходят»): оригинал + версии А/Б/В, у каждой — что изменено и замер похожести.
// Делает tools/uniq_recut.py, замер tools/similarity.py, данные knowledge/uniq.json.
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";

const LIMIT = 80;  // от 80 % совпадения отпечаток считает ролик тем же видео (vPDQ)

function Meter({ label, v }: { label: string; v?: number }) {
  if (v == null) return null;
  const ok = v < LIMIT;
  return (
    <div style={{ fontSize: 13, display: "flex", justifyContent: "space-between", padding: "3px 0" }}>
      <span>{label}</span><b style={{ color: ok ? "#1a8a3a" : "#c0392b" }}>{v} % {ok ? "— новое" : "— повтор"}</b>
    </div>);
}

export default function Uniq() {
  const { data, error } = useLoad(api.uniq);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const vid = { width: "100%", borderRadius: 10, marginTop: 8, background: "#000", aspectRatio: "9 / 16" } as const;
  return (
    <div className="pm">
      <section className="pm-goal">
        <span className="pm-chip">Уникализация</span>
        <h1>Один ролик — три новые версии</h1>
        <p style={{ color: "#cfcfcf", fontSize: 14, margin: "8px 0 0" }}>
          Чтобы Instagram не узнал повтор, меняем и картинку, и звук: кадр крупнее на 6 %, голос выше на 5 %, другое начало и свой заголовок.
          Под каждой версией — насколько она похожа на оригинал. Меньше {LIMIT} % — для проверки это уже другое видео.</p>
      </section>
      {data.videos.length === 0 && <p className="muted">Пока ни одного ролика.</p>}
      {data.videos.map((v) => (
        <section key={v.name} style={{ marginTop: 18 }}>
          <h2 className="pm-h">{v.name}</h2>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, minmax(200px, 1fr))", gap: 14 }}>
            <figure className="pm-card" style={{ margin: 0, outline: "2px solid #999" }}>
              <b>Оригинал</b>
              {v.original ? <video src={v.original} controls preload="metadata" playsInline style={vid} /> : <p className="muted">файла оригинала нет</p>}
              <figcaption style={{ fontSize: 13, marginTop: 6 }}>как выложен впервые</figcaption>
            </figure>
            {v.variants.map((x) => (
              <figure key={x.id} className="pm-card" style={{ margin: 0 }}>
                <b>{x.platform}</b>
                {x.url ? <video src={x.url} controls preload="metadata" playsInline style={vid} /> : <p className="muted">ещё собирается</p>}
                {x.title && <p style={{ fontSize: 13, margin: "6px 0 4px" }}>«{x.title}»</p>}
                <Meter label="Картинка похожа" v={x.pic} />
                <Meter label="Звук похож" v={x.sound} />
                <ul style={{ fontSize: 12, margin: "6px 0 0", paddingLeft: 16, opacity: 0.8 }}>{x.changed.map((c) => <li key={c}>{c}</li>)}</ul>
              </figure>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
