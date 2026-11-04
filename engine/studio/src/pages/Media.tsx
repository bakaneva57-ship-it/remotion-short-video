// Медиатека: вставки по категориям (кадр 9:16, «когда ставить»), шрифты образцом своего начертания, рефы с плёнкой.
import { useEffect, useState } from "react";
import { api, type Font, type Insert } from "../api";
import { Strip } from "../ui/marks";
import { Problem, useLoad } from "../ui/useLoad";

type Tab = "inserts" | "fonts" | "refs";
const TABS: { id: Tab; label: string }[] = [
  { id: "inserts", label: "Вставки" }, { id: "fonts", label: "Шрифты" }, { id: "refs", label: "Рефы" },
];
// пометки каталога data/library.json (scripts/build_library.py)
const FLAG: Record<string, string> = {
  sub: "вшиты субтитры", wm: "водяной знак", brand: "виден бренд", lowres: "низкое качество",
  private: "внутренний чат", bars: "поля обрезаны",
};
const SAMPLE = "Съешь же ещё этих мягких французских булок";

const isVideo = (url: string) => /\.(mp4|mov|m4v|webm)$/i.test(url);

// Кадр вставки: у видео — первый кадр, при наведении играет без звука; фото — картинкой (у фото нет длительности).
function InsertCell({ it }: { it: Insert }) {
  const video = isVideo(it.url);
  const meta = [video && it.duration ? `${it.duration.toFixed(1)} с` : "фото", it.orientation !== "вертикальное" ? it.orientation : ""]
    .filter(Boolean).join(", ");
  return (
    <figure className="insert">
      <div className="frame">
        {video ? (
          <video src={`${it.url}#t=0.3`} preload="metadata" muted playsInline loop
            onMouseEnter={(e) => void e.currentTarget.play().catch(() => {})}
            onMouseLeave={(e) => e.currentTarget.pause()} aria-label={it.name} />
        ) : <img src={it.url} alt={it.name} loading="lazy" />}
      </div>
      <figcaption>
        <span className="name">{it.name}</span>
        <span className="small muted">{it.when}</span>
        <span className="small muted">{meta}</span>
        {it.flags.length > 0 && <span className="small pencil-text">{it.flags.map((f) => FLAG[f] ?? f).join(", ")}</span>}
      </figcaption>
    </figure>
  );
}

// Шрифт подгружается из library/fonts и показывает образец своим же начертанием.
function FontRow({ f }: { f: Font }) {
  const [state, setState] = useState<"loading" | "ok" | "fail">("loading");
  useEffect(() => {
    const face = new FontFace(f.family, `url("${encodeURI(f.url)}")`);
    face.load().then((ff) => { document.fonts.add(ff); setState("ok"); }, () => setState("fail"));
  }, [f]);
  return (
    <li className="font-row">
      <span className="small muted">{f.name}</span>
      {state === "fail" ? <span className="small status-fail">файл шрифта не читается</span> : (
        <span className="font-sample" style={{ fontFamily: state === "ok" ? `"${f.family}"` : undefined }}>{SAMPLE}</span>
      )}
    </li>
  );
}

export default function Media() {
  const { data, error } = useLoad(api.media);
  const [tab, setTab] = useState<Tab>("inserts");
  const [cat, setCat] = useState<string | null>(null);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const total = data.inserts.reduce((n, c) => n + c.items.length, 0);
  const current = data.inserts.find((c) => c.category === (cat ?? data.inserts[0]?.category));

  return (
    <>
      <header className="page-head">
        <h1>Медиатека</h1>
        <p>То, из чего собираются ролики: {total} вставок в {data.inserts.length} категориях, {data.fonts.length} шрифтов,
          {" "}{data.refs.length} рефов. Фото героини ({data.persona}) лежат в library/persona и здесь не показываются.</p>
      </header>

      <div className="toggle" role="group" aria-label="Что показать" style={{ marginBottom: 24 }}>
        {TABS.map((t) => (
          <button key={t.id} aria-pressed={tab === t.id} onClick={() => setTab(t.id)}>{t.label}</button>
        ))}
      </div>

      {tab === "inserts" && (
        <section className="section">
          <div className="chips" role="group" aria-label="Категории вставок">
            {data.inserts.map((c) => (
              <button key={c.category} aria-pressed={c === current} onClick={() => setCat(c.category)}>
                {c.category} <span className="muted">{c.items.length}</span>
              </button>
            ))}
          </div>
          <p className="muted small" style={{ margin: "12px 0 16px" }}>Наведите на кадр, чтобы посмотреть вставку. Красным —
            то, что мешает поставить её в ролик как есть.</p>
          <div className="contact">
            {current?.items.map((it) => <InsertCell key={it.id} it={it} />)}
          </div>
        </section>
      )}

      {tab === "fonts" && (
        <section className="section">
          <ul className="list">{data.fonts.map((f) => <FontRow key={f.url} f={f} />)}</ul>
        </section>
      )}

      {tab === "refs" && (
        <section className="section">
          {data.refs.map((r) => (
            <div key={r.id} className="style-row">
              <div className="style-meta">
                <h3>{r.author}</h3>
                <span className="muted small">{r.platform}</span>
                <div className="facts"><span>планов {r.shots}</span>
                  {r.url && <a href={r.url} target="_blank" rel="noreferrer">открыть оригинал</a>}</div>
              </div>
              <Strip frames={r.frames} emptyText="не разобран" />
            </div>
          ))}
        </section>
      )}
    </>
  );
}
