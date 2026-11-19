// Живая правка текста слайда (19.11): html слайда в iframe, строки правятся прямо на слайде; после правки сервер пересобирает html и PNG,
// PNG можно скачать сразу. Правка сбрасывает допуск Критика — Студия покажет «правлено вручную».
import { useEffect, useRef, useState } from "react";
import type { Carousel } from "../api";

const num = (f: string) => f.replace(/\.png$/, "");
// Узел-строка: элемент без вложенных тегов, но с текстом (с <b> внутри — не правим, чтобы не сломать разметку).
const isLeaf = (el: Element) => !el.children.length && !!el.textContent?.trim() && !["STYLE", "SCRIPT", "TITLE"].includes(el.tagName);

export function CarouselEditor({ c, start, onClose, onSaved }: { c: Carousel; start: number; onClose: () => void; onSaved: () => void }) {
  const [i, setI] = useState(start);
  const [state, setState] = useState<{ kind: "idle" | "saving" | "saved" | "error"; msg?: string }>({ kind: "idle" });
  const [rev, setRev] = useState(0); // меняется после сохранения → скачивание берёт свежий PNG
  const frame = useRef<HTMLIFrameElement>(null);
  const pending = useRef(0);
  const n = num(c.slides[i]);
  const base = `/api/carousels/${encodeURIComponent(c.project)}/${encodeURIComponent(c.name)}`;

  useEffect(() => {
    const k = (e: KeyboardEvent) => { if (e.key === "Escape" && !(document.activeElement instanceof HTMLIFrameElement)) onClose(); };
    window.addEventListener("keydown", k);
    return () => window.removeEventListener("keydown", k);
  }, [onClose]);

  const wire = () => {
    const doc = frame.current?.contentDocument;
    if (!doc) return;
    if (doc.title === "Студия завода") { setState({ kind: "error", msg: "Студия запущена до появления правки — нужен перезапуск Студии (tools/factory studio), тогда здесь откроется сам слайд" }); doc.body.innerHTML = ""; return; }
    const leaves = [...doc.body.querySelectorAll("*")].filter(isLeaf) as HTMLElement[];
    const s = doc.createElement("style");
    s.textContent = "[data-live]{cursor:text;outline:2px dashed transparent;outline-offset:4px;transition:outline-color .12s}[data-live]:hover{outline-color:#e0457b99}[data-live]:focus{outline:2px solid #e0457b}";
    doc.head.appendChild(s);
    for (const el of leaves) {
      const text = () => (el.textContent ?? "").trim();
      const nth = () => leaves.filter((x) => x.textContent?.trim() === (el.dataset.cur ?? "")).indexOf(el);
      el.dataset.live = "1";
      el.dataset.cur = text();
      el.contentEditable = "plaintext-only";
      el.spellcheck = true;
      el.addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); el.blur(); } });
      el.addEventListener("blur", () => {
        const cur = el.dataset.cur ?? "", now = text();
        if (!now) { el.textContent = cur; return; }
        if (now === cur) return;
        const at = Math.max(0, nth());
        el.dataset.cur = now;
        pending.current += 1;
        setState({ kind: "saving" });
        fetch(`${base}/edit/${n}`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ cur, text: now, nth: at }) })
          .then(async (r) => { if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail ?? r.statusText); })
          .then(() => { setRev((v) => v + 1); setState({ kind: "saved" }); onSaved(); })
          .catch((e: Error) => { el.dataset.cur = cur; el.textContent = cur; setState({ kind: "error", msg: e.message }); })
          .finally(() => { pending.current -= 1; });
      });
    }
  };

  const status = state.kind === "saving" ? "Сохраняю и пересобираю PNG…" : state.kind === "saved" ? "Сохранено, PNG обновлён" : state.kind === "error" ? `Не сохранилось: ${state.msg}` : "Кликни по строке на слайде и поправь. Enter или клик в сторону — сохранить.";
  return (
    <div onClick={onClose} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,.8)", zIndex: 60, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div onClick={(e) => e.stopPropagation()} style={{ background: "var(--card, #fff)", borderRadius: 10, padding: 14, maxHeight: "96vh", display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
          <b>Правка текста · {c.title}</b>
          <span style={{ flex: 1 }} />
          {c.slides.map((f, k) => <button key={f} className="small-btn" onClick={() => setI(k)} style={k === i ? { fontWeight: 700, borderColor: "#e0457b" } : undefined}>{k + 1}</button>)}
          <a className="small-btn" href={`${base}/live-png/${n}.png?v=${rev}`} download={`${c.name}-${n}.png`}
            style={{ textDecoration: "none", padding: "7px 12px", border: "1px solid var(--line)", borderRadius: 6, background: "#fff", color: "var(--ink)", fontWeight: 600 }}
            onClick={(e) => { if (pending.current > 0) { e.preventDefault(); alert("Ещё сохраняю правку, секунду"); } }}>Скачать PNG слайда {i + 1}</a>
          <button className="small-btn" onClick={onClose}>Закрыть</button>
        </div>
        <div style={{ width: 540, height: 675, overflow: "hidden", borderRadius: 6, boxShadow: "0 0 0 1px #0003" }}>
          <iframe key={n} ref={frame} src={`${base}/live/${n}.html`} title={`Слайд ${n}`} onLoad={wire}
            style={{ width: 1080, height: 1350, border: 0, transform: "scale(.5)", transformOrigin: "0 0" }} />
        </div>
        <div className="small" style={{ color: state.kind === "error" ? "#b3261e" : undefined }} role="status">{status}</div>
        <div className="small muted">Правка меняет слайд — допуск Критика снимается, нужна новая проверка.</div>
      </div>
    </div>
  );
}
