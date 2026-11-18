import { VoiceTextarea } from "../ui/VoiceField";
// «Карусели» (17.11): ленты слайдов 1080×1350 из projects/*/carousels/*/png, клик — крупно со стрелками, под каждой поле «Правка» (событие carousel.note в Базу).
import { useEffect, useState } from "react";
import { api, type Carousel } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { FindingsList } from "./Findings";
import { AnswerBox } from "../ui/AnswerBox";

const src = (c: Carousel, f: string) => `/api/carousels/${c.project}/${c.name}/png/${f}?v=${c.review?.revision ?? "legacy"}`;

function One({ c, reload }: { c: Carousel; reload: () => void }) {
  const [big, setBig] = useState<number | null>(null);
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const n = c.slides.length;
  useEffect(() => {
    if (big === null) return;
    const k = (e: KeyboardEvent) => {
      if (e.key === "ArrowRight") setBig((b) => (b === null ? b : Math.min(n - 1, b + 1)));
      else if (e.key === "ArrowLeft") setBig((b) => (b === null ? b : Math.max(0, b - 1)));
      else if (e.key === "Escape") setBig(null);
    };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [big, n]);
  const save = () => {
    setBusy(true);
    api.carouselNote(c.project, c.name, text).then(() => { setText(""); reload(); }, (e: Error) => alert(`Не сохранилось: ${e.message}`)).finally(() => setBusy(false));
  };
  return (
    <section style={{ marginBottom: 18 }}>
      <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between", gap: 12, flexWrap: "wrap", marginBottom: 8 }}>
        <h3 style={{ margin: 0 }}>{c.title} <small className="muted">{c.project} · {n} слайдов</small></h3>
        {c.review?.allowed !== false && <a className="small-btn" href={`/api/carousels/${encodeURIComponent(c.project)}/${encodeURIComponent(c.name)}/download`} download
          style={{ display: "inline-block", whiteSpace: "nowrap", textDecoration: "none", padding: "7px 12px", border: "1px solid var(--line)", borderRadius: 6, background: "#fff", color: "var(--ink)", fontWeight: 500 }}>Скачать все слайды (ZIP)</a>}
      </div>
      {c.review?.required && <div className="pm-card" style={{ marginBottom: 10, padding: "10px 12px" }}>
        <b>{c.review.verdict}</b>
        <span> · Техническая проверка: {c.review.technical_passed ? "пройдена" : "в работе"}</span>
        {c.review.allowed && <details style={{ marginTop: 6 }}><summary>Что проверил Критик · {c.review.taste_score}/100</summary>
          <p className="small muted">Редакторская оценка понятности, речи и оформления. Охваты не прогнозирует.</p>
          {Object.entries(c.review.criteria ?? {}).map(([key, value]) => <p className="small" key={key}>{value.reason} · {value.score}/100</p>)}
        </details>}
        {!c.review.allowed && <p className="small" style={{ marginBottom: 0 }}>Исправляю замечания перед показом. Здесь появится проверенная версия.</p>}
      </div>}
      {c.review?.allowed !== false && <div style={{ display: "flex", gap: 8, overflowX: "auto", paddingBottom: 6 }}>
        {c.slides.map((f, i) => (
          <img key={f} src={src(c, f)} alt={`Слайд ${i + 1}`} loading="lazy" onClick={() => setBig(i)}
            style={{ height: 300, aspectRatio: "1080 / 1350", width: 240, objectFit: "cover", borderRadius: 6, cursor: "zoom-in", flex: "none" }} />
        ))}
      </div>}
      <div style={{ display: "flex", gap: 8, marginTop: 6, alignItems: "flex-start" }}>
        <VoiceTextarea value={text} rows={2} placeholder="Правка к карусели: что поменять (номер слайда и суть)" onValueChange={setText} style={{ flex: 1 }} />
        <button disabled={busy || !text.trim()} onClick={save}>Сохранить правку</button>
      </div>
      {c.notes.map((x) => <p key={x.id} className="muted" style={{ margin: "4px 0 0" }}>{x.time.slice(0, 16).replace("T", " ")}: {x.text}</p>)}
      {big !== null && (
        <div onClick={() => setBig(null)} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,.85)", zIndex: 50, display: "flex", alignItems: "center", justifyContent: "center", gap: 16 }}>
          <button onClick={(e) => { e.stopPropagation(); setBig(Math.max(0, big - 1)); }}>←</button>
          <img src={src(c, c.slides[big])} alt={`Слайд ${big + 1}`} onClick={(e) => e.stopPropagation()} style={{ maxHeight: "94vh", maxWidth: "80vw" }} />
          <button onClick={(e) => { e.stopPropagation(); setBig(Math.min(n - 1, big + 1)); }}>→</button>
          <span style={{ position: "absolute", bottom: 10, color: "#fff" }}>{big + 1} / {n}</span>
        </div>
      )}
    </section>
  );
}

// 18.11 её слова: «разговоры про карусели перенесла в карусели… плашка, что я могу подкидывать идеи… вопросы от Клода…
// план — 2 карусели в день». Сверху плашка-идея, ниже идеи и вопросы-интервью, ещё ниже готовые карусели.
function Talk() {
  const [k, setK] = useState(0);
  return <div style={{ marginBottom: 18 }}>
    <div className="pm-card" style={{ borderLeft: "4px solid #e0457b", padding: "10px 12px" }}>
      <b>💬 Подкинуть идею или историю</b> <span className="muted">— о чём могу рассказать, что понравилось. Можно голосом 🎙. План: 2 карусели в день</span>
      <AnswerBox placeholder="Например: могу рассказать, как переехала во Вьетнам и первый заказ…" onSend={(t) => api.findingIdea(t).then(() => setK(k + 1))} />
    </div>
    <FindingsList key={k} page="carousels" />
  </div>;
}

export default function Carousels() {
  const { data, error, reload } = useLoad(api.carousels);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  return <div><Talk /><div className="title-row"><h2>Карусели</h2><button className="small-btn" onClick={reload}>Обновить карусели</button></div>{data.map((c) => <One key={c.id} c={c} reload={reload} />)}</div>;
}
