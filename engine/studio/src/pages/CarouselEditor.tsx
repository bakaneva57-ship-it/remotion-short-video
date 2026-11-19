// Живая правка текста и положения блоков. После сохранения сервер обновляет HTML и PNG.
import { useEffect, useRef, useState } from "react";
import type { Carousel } from "../api";

const num = (f: string) => f.replace(/\.png$/, "");
// Узел-строка: элемент без вложенных тегов, но с текстом (с <b> внутри — не правим, чтобы не сломать разметку).
const isLeaf = (el: Element) => !el.children.length && !!el.textContent?.trim() && !["STYLE", "SCRIPT", "TITLE"].includes(el.tagName);

export function CarouselEditor({ c, start, onClose, onSaved }: { c: Carousel; start: number; onClose: () => void; onSaved: () => void }) {
  const [i, setI] = useState(start);
  const [state, setState] = useState<{ kind: "idle" | "saving" | "saved" | "error"; msg?: string }>({ kind: "idle" });
  const [mode, setMode] = useState<"text" | "layout">("text");
  const [layoutRev, setLayoutRev] = useState(0);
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

  const applyMode = (doc: Document) => {
    doc.documentElement.dataset.editorMode = mode;
    for (const el of doc.querySelectorAll<HTMLElement>("[data-live]")) {
      el.contentEditable = mode === "text" ? "plaintext-only" : "false";
    }
  };

  useEffect(() => {
    const doc = frame.current?.contentDocument;
    if (doc) applyMode(doc);
  }, [mode]);

  const saveLayout = async (move?: { block: string; dx: number; dy: number }, undo?: () => void) => {
    if (pending.current) return;
    pending.current += 1;
    setState({ kind: "saving" });
    try {
      const response = await fetch(`${base}/layout/${n}`, move ? {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(move),
      } : { method: "DELETE" });
      if (!response.ok) {
        const detail = (await response.json().catch(() => ({}))).detail;
        throw new Error(typeof detail === "string" ? detail : response.statusText);
      }
      const { changed } = await response.json();
      if (!changed) {
        undo?.();
        setState({ kind: "idle" });
        return;
      }
      setLayoutRev((v) => v + 1);
      setRev((v) => v + 1);
      setState({ kind: "saved" });
      onSaved();
    } catch (e) {
      undo?.();
      setState({ kind: "error", msg: e instanceof Error ? e.message : String(e) });
    } finally {
      pending.current -= 1;
    }
  };

  const wireLayout = (doc: Document) => {
    const root = doc.documentElement;
    let drag: { el: HTMLElement; key: string; id: number; x: number; y: number;
      dx: number; dy: number; transform: string } | undefined;

    doc.addEventListener("pointerdown", (event) => {
      if (root.dataset.editorMode !== "layout" || event.button !== 0 || drag || pending.current) return;
      // Элементы iframe принадлежат другому window.
      const el = (event.target as Element | null)?.closest<HTMLElement>("[data-layout-key]");
      const key = el?.dataset.layoutKey;
      if (!el || !key) return;
      event.preventDefault();
      root.setPointerCapture(event.pointerId);
      drag = {
        el, key, id: event.pointerId, x: event.clientX, y: event.clientY,
        dx: Number(el.dataset.layoutDx), dy: Number(el.dataset.layoutDy),
        transform: el.style.transform,
      };
      root.dataset.dragging = "true";
    });

    doc.addEventListener("pointermove", (event) => {
      if (!drag || drag.id !== event.pointerId) return;
      // clientX/clientY внутри iframe уже измеряются в координатах слайда.
      const dx = drag.dx + Math.round(event.clientX - drag.x);
      const dy = drag.dy + Math.round(event.clientY - drag.y);
      drag.el.style.transform = `translate(${dx}px, ${dy}px)`;
    });

    const finish = (event: PointerEvent) => {
      if (!drag || drag.id !== event.pointerId) return;
      const start = drag;
      drag = undefined;
      delete root.dataset.dragging;
      const undo = () => { start.el.style.transform = start.transform; };
      const dx = start.dx + Math.round(event.clientX - start.x);
      const dy = start.dy + Math.round(event.clientY - start.y);
      if (event.type !== "pointerup" || (dx === start.dx && dy === start.dy)) {
        undo();
        return;
      }
      void saveLayout({ block: start.key, dx, dy }, undo);
    };
    for (const type of ["pointerup", "pointercancel", "lostpointercapture"] as const) {
      doc.addEventListener(type, finish);
    }
    doc.addEventListener("dragstart", (event) => {
      if (root.dataset.editorMode === "layout") event.preventDefault();
    });
  };

  const wire = () => {
    const doc = frame.current?.contentDocument;
    if (!doc) return;
    if (doc.title === "Студия завода") { setState({ kind: "error", msg: "Студия запущена до появления правки — нужен перезапуск Студии (tools/factory studio), тогда здесь откроется сам слайд" }); doc.body.innerHTML = ""; return; }
    const leaves = [...doc.body.querySelectorAll("*")].filter(isLeaf) as HTMLElement[];
    const s = doc.createElement("style");
    s.textContent = `[data-editor-mode="text"] [data-live]{cursor:text;outline:2px dashed transparent;outline-offset:4px;transition:outline-color .12s}[data-editor-mode="text"] [data-live]:hover{outline-color:#e0457b99}[data-editor-mode="text"] [data-live]:focus{outline:2px solid #e0457b}
      [data-editor-mode="layout"] [data-layout-key]{cursor:grab;touch-action:none;user-select:none}
      [data-editor-mode="layout"] [data-layout-key]:hover{outline:2px dashed #e0457b;outline-offset:-2px}
      [data-dragging] *{cursor:grabbing !important}`;
    doc.head.appendChild(s);
    for (const el of leaves) {
      const text = () => (el.textContent ?? "").trim();
      const nth = () => leaves.filter((x) => x.textContent?.trim() === (el.dataset.cur ?? "")).indexOf(el);
      el.dataset.live = "1";
      el.dataset.cur = text();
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
    applyMode(doc);
    wireLayout(doc);
  };

  const status = state.kind === "saving" ? "Сохраняю и пересобираю PNG…" : state.kind === "saved" ? "Сохранено, PNG обновлён" : state.kind === "error" ? `Не сохранилось: ${state.msg}` : mode === "layout" ? "Перетащи блок мышкой. Положение сохранится, когда отпустишь." : "Кликни по строке на слайде и поправь. Enter или клик в сторону — сохранить.";
  return (
    <div onClick={onClose} style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,.8)", zIndex: 60, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div onClick={(e) => e.stopPropagation()} style={{ background: "var(--card, #fff)", borderRadius: 10, padding: 14, maxHeight: "96vh", display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ display: "flex", gap: 6, alignItems: "center", flexWrap: "wrap" }}>
          <b>Правка слайда · {c.title}</b>
          <button className="small-btn" aria-pressed={mode === "text"} disabled={state.kind === "saving"} onClick={() => { setMode("text"); setState({ kind: "idle" }); }}>Текст</button>
          <button className="small-btn" aria-pressed={mode === "layout"} disabled={state.kind === "saving"} onClick={() => { setMode("layout"); setState({ kind: "idle" }); }}>Положение</button>
          {mode === "layout" && <button className="small-btn" disabled={state.kind === "saving"} onClick={() => void saveLayout()}>Сбросить положение</button>}
          <span style={{ flex: 1 }} />
          {c.slides.map((f, k) => <button key={f} className="small-btn" disabled={state.kind === "saving"} onClick={() => { if (!pending.current) { setI(k); setState({ kind: "idle" }); } }} style={k === i ? { fontWeight: 700, borderColor: "#e0457b" } : undefined}>{k + 1}</button>)}
          <a className="small-btn" href={`${base}/live-png/${n}.png?v=${rev}`} download={`${c.name}-${n}.png`}
            style={{ textDecoration: "none", padding: "7px 12px", border: "1px solid var(--line)", borderRadius: 6, background: "#fff", color: "var(--ink)", fontWeight: 600 }}
            onClick={(e) => { if (pending.current > 0) { e.preventDefault(); alert("Ещё сохраняю правку, секунду"); } }}>Скачать PNG слайда {i + 1}</a>
          <button className="small-btn" onClick={onClose}>Закрыть</button>
        </div>
        <div style={{ width: 540, height: 675, overflow: "hidden", borderRadius: 6, boxShadow: "0 0 0 1px #0003" }}>
          <iframe key={`${n}:${layoutRev}`} ref={frame} src={`${base}/live/${n}.html`} title={`Слайд ${n}`} onLoad={wire}
            style={{ width: 1080, height: 1350, border: 0, transform: "scale(.5)", transformOrigin: "0 0" }} />
        </div>
        <div className="small" style={{ color: state.kind === "error" ? "#b3261e" : undefined }} role="status">{status}</div>
        <div className="small muted">Правка меняет слайд — допуск Критика снимается, нужна новая проверка.</div>
      </div>
    </div>
  );
}
