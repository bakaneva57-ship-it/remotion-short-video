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
export function FindingsList({ onAnswer, page }: { onAnswer?: (title: string) => void; page: string }) {
  const { data, error, reload } = useLoad(api.findings);
  const { colors, set } = useColors();
  if (error) return <Problem error={error} />;
  if (!data) return <p className="muted">Загружаю…</p>;
  const items = data.items.filter((f) => (f.page ?? "plan") === page);
  return (
    <div className="pm fd-wrap">
      {items.length === 0 && <p className="muted">Пока пусто — первое исследование появится здесь.</p>}
      <div className="fd-grid">
        <Limited items={items} limit={7} render={(f) => (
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
            {f.ask && <div className="fd-ask"><span>❓ {f.ask}</span>
              <AnswerBox answers={f.answers} onSend={(t) => api.findingAnswer(f.id, t).then(reload)} />
              {onAnswer && <button type="button" className="kit-link" onClick={() => onAnswer(f.title)}>обсудить в чате</button>}</div>}
          </article>
        )} />
      </div>
    </div>
  );
}
