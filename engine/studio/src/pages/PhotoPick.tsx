// «Фото: выбери» (её решение 19.11: «выбор фото — это мой вкус… подбери кандидатов, а я отмечу галочками»).
// Отмеченные = быстрый набор для каруселей: Claude берёт только их. Данные: knowledge/photo-pick.json.
import { useEffect, useRef, useState } from "react";
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";

type Mark = "picked" | "rejected" | "none";

export default function PhotoPick() {
  const { data, error } = useLoad(api.photoPick);
  const [open, setOpen] = useState(() => location.hash === "#carousel-photos");
  const [marks, setMarks] = useState<Record<string, Mark>>({});
  const pending = useRef(new Set<string>());
  const [failed, setFailed] = useState<Record<string, string>>({});
  const [show, setShow] = useState<"new" | "picked" | "all">("new");
  useEffect(() => {
    if (!data) return;
    const m: Record<string, Mark> = {};
    data.picked.forEach((f) => (m[f] = "picked"));
    data.rejected.forEach((f) => (m[f] = "rejected"));
    setMarks(m);
  }, [data]);
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const set = async (f: string, mark: Mark) => {
    if (pending.current.has(f)) return;
    pending.current.add(f);
    const before = marks[f] ?? "none";
    const next = before === mark ? "none" : mark;
    setFailed((current) => ({ ...current, [f]: "" }));
    setMarks((current) => ({ ...current, [f]: next }));
    try {
      await api.photoPickSet(f, next);
    } catch (e) {
      setMarks((current) => ({ ...current, [f]: before }));
      setFailed((current) => ({ ...current, [f]: e instanceof Error ? e.message : String(e) }));
    } finally {
      pending.current.delete(f);
    }
  };
  const picked = Object.values(marks).filter((x) => x === "picked").length;
  const list = data.candidates.filter((f) => show === "all" || (show === "picked" ? marks[f] === "picked" : !marks[f] || marks[f] === "none"));
  return (
    <details id="carousel-photos" className="carousel-fold" open={open} onToggle={(e) => setOpen(e.currentTarget.open)}>
      <summary>Твои фото для каруселей: {picked} ✓</summary>
      {open && <div>
      <div style={{ display: "flex", gap: 8, margin: "8px 0" }}>
        {(["new", "picked", "all"] as const).map((k) => (
          <button key={k} className={show === k ? "th-ok" : ""} onClick={() => setShow(k)}>
            {k === "new" ? "Не разобраны" : k === "picked" ? "Мои ✓" : "Все"}</button>))}
      </div>
      {Object.entries(failed).filter(([, error]) => error).map(([file, error]) =>
        <p key={file} role="alert">Не удалось сохранить {file}. {error}</p>)}
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill,minmax(150px,1fr))", gap: 8 }}>
        {list.map((f) => {
          const m = marks[f] ?? "none";
          return (
            <div key={f} style={{ position: "relative", borderRadius: 10, overflow: "hidden",
              outline: m === "picked" ? "4px solid #2e9e5b" : "none", opacity: m === "rejected" ? 0.3 : 1 }}>
              <img src={`/api/photo-pick/img?f=${encodeURIComponent(f)}`} loading="lazy" alt=""
                style={{ width: "100%", aspectRatio: "4/5", objectFit: "cover", display: "block", cursor: "pointer" }}
                onClick={() => set(f, "picked")} />
              <div style={{ position: "absolute", bottom: 6, left: 6, right: 6, display: "flex", gap: 6 }}>
                <button style={{ flex: 1 }} className={m === "picked" ? "th-ok" : ""} onClick={() => set(f, "picked")}>✓</button>
                <button style={{ flex: 1 }} className="bd-drop" onClick={() => set(f, "rejected")}>✕</button>
              </div>
            </div>);
        })}
      </div>
      {list.length === 0 && <p className="muted">Здесь пусто.</p>}
      </div>}
    </details>
  );
}
