// Пять чужих рефов с цифрами, причинами выбора и темами под её опыт; снятая тема сохраняется до загрузки.
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api, type DailyRecipe as Recipe } from "../api";
import { Problem, useLoad } from "./useLoad";
import { AnswerBox } from "./AnswerBox";
import { ColorPick, useColors } from "./ColorPick";
import "./daily-recipe.css";

function RecipeCard({ card, color, onColor }: { card: Recipe["cards"][number]; color?: string; onColor: (v: string) => void }) {
  const navigate = useNavigate();
  const [topic, setTopic] = useState(card.selected_topic ?? -1);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [analysis, setAnalysis] = useState("");
  const [comments, setComments] = useState<{ time: string; text: string }[]>(card.comments ?? []);
  const send = async () => {
    setBusy(true); setError("");
    try { const result = await api.recipeFilmed(card.id, topic); navigate(result.upload_url); }
    catch (e) { setError((e as Error).message); }
    finally { setBusy(false); }
  };
  return <article className="recipe-card" style={color ? { background: color } : undefined}>
    <div className="recipe-metrics"><span><ColorPick value={color} onPick={onColor} /> {card.author} · {card.url.includes("youtube") ? "YouTube" : card.url.includes("tiktok") ? "TikTok" : "Instagram"}</span><span>{card.views.toLocaleString("ru")} просмотров · {card.ratio.toLocaleString("ru", { maximumFractionDigits: 1 })}× медианы</span></div>
    <h3><a href={card.url} target="_blank" rel="noreferrer">{card.title}</a></h3>
    <p className="recipe-mechanism">{card.mechanism}</p>
    <details><summary>Почему выбрали и что снять</summary>
      <p>{card.why}</p>
      <fieldset disabled={busy || card.selected_topic !== null}>
        <legend>Выбери тему, которую сняла</legend>
        {card.topics.map((text, i) => <label key={text}><input type="radio" name={card.id} checked={topic === i} onChange={() => setTopic(i)} /><span>{text}</span></label>)}
      </fieldset>
      <button type="button" className="kit-link" onClick={() => analysis ? setAnalysis("") : api.doc(card.analysis).then((d) => setAnalysis(d.text), (e: Error) => setError(e.message))}>
        {analysis ? "Закрыть разбор" : "Открыть сохранённый разбор"}</button>
      {analysis && <pre className="kit-doc">{analysis}</pre>}
    </details>
    <div className="recipe-action"><button type="button" onClick={send} disabled={busy || topic < 0}>{busy ? "Сохраняю…" : card.selected_topic !== null ? "Загрузить исходник" : "Снято → в монтаж"}</button>
      <span>{topic < 0 ? "Раскрой темы и выбери снятую" : "Дальше — загрузка исходника"}</span></div>
    <AnswerBox placeholder="Твой комментарий: подходит ли реф, что не так (можно голосом)" answers={comments}
      onSend={(t) => api.recipeComment(card.id, t).then((r) => setComments([...comments, r]))} />
    {error && <p role="alert">{error}</p>}
  </article>;
}

export function DailyRecipe() {
  const { data, error, reload } = useLoad(api.dailyRecipe);
  const { colors, set } = useColors();
  if (error) return <><Problem error={error} /><button onClick={reload}>Повторить</button></>;
  if (!data) return <p>Собираю рецепт дня…</p>;
  return <section className="daily-recipe">
    <div className="recipe-heading"><h2>Рецепт дня</h2><span>{new Date(`${data.date}T12:00:00`).toLocaleDateString("ru", { day: "numeric", month: "long" })} · 5 рефов, 15 тем</span></div>
    <p className="muted">Посмотри чужой ролик, выбери свою тему и сними. Цифры из библиотеки, замер {data.measured.split("-").reverse().join(".")}. Новая подборка каждый день.</p>
    <div className="recipe-grid">{data.cards.map((card) => <RecipeCard key={card.id} card={card} color={colors[`recipe:${card.id}`]} onColor={(v) => set(`recipe:${card.id}`, v)} />)}</div>
  </section>;
}
