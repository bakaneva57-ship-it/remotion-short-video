// «Уникализация» (её правка 17.11: «зачем разные версии инст/ютуб/тик ток… бэкэнд не показывай… вот это оригинальный ролик, а вот 3 версии
// уникализированные, вот таким параметрам они подходят»): оригинал + версии А/Б/В, у каждой — что изменено и замер похожести.
// Делает tools/uniq_recut.py, замер tools/similarity.py, данные knowledge/uniq.json.
import { api } from "../api";
import { useState } from "react";
import { Problem, useLoad } from "../ui/useLoad";
import "./plan.css";
import { FindingsList } from "./Findings";

const LIMIT = 80;  // от 80 % совпадения отпечаток считает ролик тем же видео (vPDQ)

function Meter({ label, v }: { label: string; v?: number }) {
  if (v == null) return null;
  const ok = v < LIMIT;
  return (
    <div style={{ fontSize: 13, display: "flex", justifyContent: "space-between", padding: "3px 0" }}>
      <span>{label}</span><b style={{ color: ok ? "#1a8a3a" : "#c0392b" }}>{v} % {ok ? "— новое" : "— повтор"}</b>
    </div>);
}

const MARKS = [  // её решение 17.11: цветом — выложила или нет
  { id: "posted", label: "Выложила", color: "#2e9e4f" }, { id: "maybe", label: "Позже", color: "#e0a800" }, { id: "skip", label: "Не беру", color: "#9a9a9a" }];

function Mark({ video, variant, mark }: { video: string; variant: string; mark?: string }) {
  const [m, setM] = useState(mark ?? "");
  const pick = (id: string) => { const n = m === id ? "" : id; setM(n); api.uniqMark(video, variant, n).catch(() => setM(m)); };
  return (
    <div style={{ display: "flex", gap: 4, marginTop: 8 }}>
      {MARKS.map((x) => (
        <button key={x.id} onClick={() => pick(x.id)} style={{ flex: 1, fontSize: 12, padding: "4px 0", borderRadius: 8, cursor: "pointer",
          border: `1px solid ${x.color}`, background: m === x.id ? x.color : "transparent", color: m === x.id ? "#fff" : x.color }}>{x.label}</button>))}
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
              <figure key={x.id} className="pm-card" style={{ margin: 0, borderTop: `6px solid ${MARKS.find((k) => k.id === x.mark)?.color ?? "transparent"}` }}>
                <b>{x.platform}</b>
                {x.url ? <video src={x.url} controls preload="metadata" playsInline style={vid} /> : <p className="muted">ещё собирается</p>}
                {x.title && <p style={{ fontSize: 13, margin: "6px 0 4px" }}>«{x.title}»</p>}
                <Meter label="Картинка похожа" v={x.pic} />
                <Meter label="Звук похож" v={x.sound} />
                {x.url && <a href={x.url} download={`${v.key}-${x.id}.mp4`} style={{ display: "block", textAlign: "center", marginTop: 8, padding: "7px 0", borderRadius: 8, background: "#111", color: "#fff", textDecoration: "none", fontSize: 13 }}>Скачать</a>}
                <Mark video={v.key} variant={x.id} mark={x.mark} />
                <details style={{ marginTop: 8 }}><summary style={{ fontSize: 12, cursor: "pointer", opacity: 0.7 }}>что изменено</summary>
                  <ul style={{ fontSize: 12, margin: "4px 0 0", paddingLeft: 16, opacity: 0.8 }}>{x.changed.map((c) => <li key={c}>{c}</li>)}</ul></details>
              </figure>
            ))}
          </div>
        </section>
      ))}
      <h2 className="pm-h" style={{ marginTop: 24 }}>Что мы поняли</h2>
      <FindingsList page="uniq" />
    </div>
  );
}
