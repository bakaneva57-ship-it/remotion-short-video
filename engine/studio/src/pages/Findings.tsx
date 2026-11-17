// «Выводы» (её решение 17.11: «записывать все выводы в студии на отдельной странице карточками»): итоги исследований,
// разборов и замеров. Данные knowledge/findings.json, новые сверху. Карточки сеткой, длинное свёрнуто, у каждой цвет и поле ответа.
import { useState } from "react";
import { api } from "../api";
import { Problem, useLoad } from "../ui/useLoad";
import { Collapse, Limited } from "../ui/Collapse";
import { AnswerBox } from "../ui/AnswerBox";
import { ColorPick, useColors } from "../ui/ColorPick";
import "./plan.css";

function DocLink({ path }: { path: string }) {
  const [text, setText] = useState<string | null>(null);
  const toggle = () => (text === null ? api.doc(path).then((d) => setText(d.text), () => setText("Документ не открылся")) : setText(null));
  return <>
    <button type="button" className="kit-link" onClick={toggle}>{text === null ? "открыть список / документ" : "закрыть документ"}</button>
    {text !== null && <pre className="kit-doc">{text}</pre>}
  </>;
}

// 17.11 её слова: «давай не "выводы" а "инстаграм"» — карточки живут на странице Instagram
// 17.11 её слова: «мы должны разделять чётко разные объекты… сценарии, потом ниже идеи для карусели… гипотезы, разборы —
// всё в разных папках». Раздел — поле section, иначе по kind. Карточки по 2 в ряд, длинное свёрнуто (как в «Плане»).
// 17.11 её слова: «раздели их разными цветами, чтобы было понятнее, что есть что» — у раздела свой цвет полосы и фона.
const SECTIONS: { key: string; title: string; tone: string; approve?: boolean }[] = [
  { key: "mine", title: "🙋 Мои идеи и истории", tone: "#e0457b", approve: true },
  { key: "questions", title: "🎤 Вопросы от Claude — ответь голосом, соберу карусели", tone: "#0ea5a4" },
  { key: "script", title: "🎬 Сценарии роликов", tone: "#e8506e", approve: true },
  { key: "carousel", title: "🖼 Идеи каруселей", tone: "#8a5cf6", approve: true },
  { key: "hypothesis", title: "💡 Гипотезы", tone: "#f2a516", approve: true },
  { key: "own", title: "📊 Разборы моих роликов", tone: "#1f9d74" },
  { key: "refs", title: "👀 Разборы чужих рефов", tone: "#2f7de1" },
  { key: "other", title: "🔬 Исследования и замеры", tone: "#7a8494" },
];
type F = { kind: string; section?: string };
const sectionOf = (f: F) => f.section ?? (/сценари/i.test(f.kind) ? "script" : /карусел/i.test(f.kind) ? "carousel"
  : /гипотез/i.test(f.kind) ? "hypothesis" : f.kind === "Разбор" || /своих/i.test(f.kind) ? "own"
  : /реф/i.test(f.kind) ? "refs" : "other");

export function FindingsList({ onAnswer, page }: { onAnswer?: (title: string) => void; page: string }) {
  const { data, error, reload } = useLoad(api.findings);
  const { colors, set } = useColors();
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const all = data.items.filter((f) => (f.page ?? "plan") === page);
  const approve = (id: string) => api.findingApprove(id).then(reload, (e: Error) => alert(`Не отправилось: ${e.message}`));
  return (
    <div className="pm fd-wrap">
      {all.length === 0 && <p className="muted">Пока пусто — первое исследование появится здесь.</p>}
      {SECTIONS.map((sec) => { const items = all.filter((f) => sectionOf(f) === sec.key); return items.length === 0 ? null : (
      <section key={sec.key} className="fd-sec" style={{ ["--tone" as string]: sec.tone }}><h3 className="fd-sec-h">{sec.title} <span className="muted">{items.length}</span></h3>
      <div className="fd-grid">
        <Limited items={items} limit={6} render={(f) => (
          <article key={f.id} className="pm-card fd-card" style={{ background: colors[`finding:${f.id}`] }}>
            <div className="fd-top">
              <span>{f.kind}</span><span>{f.date.split("-").reverse().slice(0, 2).join(".")}</span>
              <ColorPick value={colors[`finding:${f.id}`]} onPick={(c) => set(`finding:${f.id}`, c)} />
            </div>
            <h3>{f.title}</h3>
            <Collapse lines={3}>
              <ul>{([] as string[]).concat(f.points ?? []).map((p) => <li key={p}>{p.startsWith("Ссылка: ") ? <a href={p.slice(8)} target="_blank" rel="noreferrer">открыть ролик ↗</a> : p}</li>)}</ul>
              {f.take && ([] as string[]).concat(f.take).length > 0 && <>
                <b>Берём себе</b>
                <ul>{([] as string[]).concat(f.take).map((p) => <li key={p}>{p}</li>)}</ul></>}
              {f.odds && <p className="fd-odds">{f.odds}</p>}
            </Collapse>
            {f.file && <DocLink path={f.file} />}
            {f.result && <p className="fd-result">✅ {f.result}</p>}
            {sec.approve && !f.ask && <AnswerBox answers={f.answers} placeholder="Что добавить: нравится / поменять / моя история (можно голосом 🎙)"
              onSend={(t) => api.findingAnswer(f.id, t).then(reload)} />}
            {sec.approve && (f.approved
              ? <p className="fd-ok">{f.running ? "⏳ Одобрено — исполнитель делает первый шаг (план + вопросы тебе), итог появится здесь" : "✓ Одобрено"}</p>
              : <><button type="button" className="small-btn fd-approve" onClick={() => approve(f.id)}>Одобрить — сделать</button>
                <small className="muted fd-hint">После нажатия Claude сам берёт идею: план слайдов + вопросы-интервью тебе здесь же; твои дополнения выше учитываются</small></>)}
            {f.ask && <div className="fd-ask"><span>❓ {f.ask}</span>
              <AnswerBox answers={f.answers} onSend={(t) => api.findingAnswer(f.id, t).then(reload)} />
              {onAnswer && <button type="button" className="kit-link" onClick={() => onAnswer(f.title)}>обсудить в чате</button>}</div>}
          </article>
        )} />
      </div></section>); })}
    </div>
  );
}
