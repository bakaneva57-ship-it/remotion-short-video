import { VoiceTextarea } from "./VoiceField";
// Пузырь «Идеи» на каждой странице Студии (её слова 11.11: «все мои идеи очень важно отмечать… отдельным окошком, баблом… чтобы
// они не терялись»): число открытых задач и идей, поле «записать идею» (сразу на доску), ссылка на доску.
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";
import "./idea-bubble.css";

export function IdeaBubble() {
  const [open, setOpen] = useState(false);
  const [text, setText] = useState("");
  const [count, setCount] = useState<number | null>(null);
  const [saved, setSaved] = useState(false);
  const load = () => api.plan().then((d) => setCount(d.tasks.filter((t) => !["done", "dropped"].includes(t.status)).length), () => undefined);
  useEffect(() => { load(); }, []);
  const save = () => {
    if (!text.trim()) return;
    api.planIdea(text).then(() => { setText(""); setSaved(true); load(); window.dispatchEvent(new Event("plan-changed")); setTimeout(() => setSaved(false), 2500); }, () => undefined);
  };
  return (
    <div className="ib">
      {open && (
        <div className="ib-panel">
          <b>Записать идею</b>
          <VoiceTextarea value={text} onValueChange={setText} placeholder="Что пришло в голову — Claude сформулирует коротко и разложит" rows={4} />
          <div className="ib-row">
            <button className="ib-save" onClick={save} disabled={!text.trim()}>Записать</button>
            {saved && <span>✓ на доске</span>}
            <Link to="/board" onClick={() => setOpen(false)}>Все задачи и идеи →</Link>
          </div>
        </div>
      )}
      <button className="ib-btn" onClick={() => setOpen(!open)} aria-expanded={open}>
        💡 Идеи и задачи{count !== null && <i>{count}</i>}
      </button>
    </div>
  );
}
