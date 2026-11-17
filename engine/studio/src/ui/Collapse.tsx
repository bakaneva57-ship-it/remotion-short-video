// Общий сворачиваемый блок (её решение 17.11, t-ui-collapse): длинное по умолчанию свёрнуто до N строк, кнопка «развернуть».
// Если текст короткий — кнопки нет. Используется в «Плане», «Задачах», «Инстаграме», «Выводах».
import { useLayoutEffect, useRef, useState, type ReactNode } from "react";
import "./kit.css";

export function Collapse({ lines = 3, children, className = "" }: { lines?: number; children: ReactNode; className?: string }) {
  const box = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);
  const [long, setLong] = useState(false);
  useLayoutEffect(() => {
    const el = box.current;
    if (el) setLong(el.scrollHeight > el.clientHeight + 2 || open);
  });
  return (
    <div className={`kit-collapse ${className}`}>
      <div ref={box} className={open ? "" : "kit-clamp"} style={open ? undefined : { maxHeight: `${lines * 1.4}em` }}>{children}</div>
      {long && <button type="button" className="kit-link" onClick={() => setOpen(!open)}>{open ? "свернуть" : "развернуть"}</button>}
    </div>
  );
}

// Секция целиком: заголовок + «показать ещё N» (её решение 17.11: ≤ 7 карточек, остальное за «Ещё N»)
export function Limited<T>({ items, limit = 7, render }: { items: T[]; limit?: number; render: (x: T) => ReactNode }) {
  const [all, setAll] = useState(false);
  const shown = all ? items : items.slice(0, limit);
  return (
    <>
      {shown.map(render)}
      {items.length > limit && <button type="button" className="kit-link kit-more" onClick={() => setAll(!all)}>{all ? "свернуть" : `Ещё ${items.length - limit}`}</button>}
    </>
  );
}
