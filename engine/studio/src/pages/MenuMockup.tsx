// Макет нового меню Студии (11.11.2026): картинка поведения до кода, по её ответам на аудит (rules/studio-ui.md п. 21–31).
// Ни к чему не подключена: кнопки ничего не делают. После её «ок» меню меняется в App.tsx.
import { useState } from "react";

type Door = { id: string; label: string; count?: number; was: string; what: string };

const DOORS: Door[] = [
  { id: "me", label: "Мне", count: 3, was: "Стол, «Тебе», «Ждёт вас»",
    what: "Всё, где нужно ваше решение: черновики на оценку, вопросы до монтажа, спорные правила. Пусто — значит, от вас ничего не нужно." },
  { id: "talk", label: "Разговорные", was: "Ролики",
    what: "Свои разговорные рилсы по проектам: в работе сверху, готовые к выкладке ниже, сделанные проекты свёрнуты. Оценка кружком и словом." },
  { id: "clips", label: "Нарезки", was: "Нарезка",
    what: "Нарезки из длинных видео (пастор, подкаст) — отдельно от разговорных. Страница остаётся, как вам нравится, только без лишних строк." },
  { id: "styles", label: "Стили", was: "Студия → Motion → стиль",
    what: "Сразу список ваших стилей, разговорных и нарезок раздельно. В стиле: его правила по слоям, ролики в нём, что умеем и чего нет." },
  { id: "upload", label: "Загрузить", was: "Входящие, YouTube",
    what: "Принести исходник, ссылку или реф. YouTube — вкладкой внутри." },
];
const SERVICE = ["Очередь задач", "База", "Медиатека", "Движки"];

const MARKS: [string, string, string][] = [
  ["Хороший", "#2f7d4f", "Лайфхак Opus — Подкастный"],
  ["Нормальный", "#9aa3ad", "Лента: 3 приёма"],
  ["Перемонтировать", "#e0b400", "Как я пишу сценарии"],
  ["Не берём", "#c0392b", "Мой совет: путешествия"],
];

export default function MenuMockup() {
  const [open, setOpen] = useState("me");
  const [svc, setSvc] = useState(false);
  const cur = DOORS.find((d) => d.id === open)!;
  return (
    <div className="mm">
      <header className="page-head">
        <h1>Макет нового меню</h1>
        <p>Как будет устроена Студия: пять разделов по вашим делам, служебное свёрнуто внизу. Это картинка: нажимайте разделы слева,
          кнопки внутри пока ничего не делают. Скажете «ок» — переделаю настоящее меню так же.</p>
      </header>

      <div className="mm-frame" aria-label="Предпросмотр новой Студии">
        <nav className="mm-nav">
          <div className="mm-brand">Студия завода</div>
          <ul>
            {DOORS.map((d) => (
              <li key={d.id}>
                <button type="button" className={d.id === open ? "on" : ""} aria-current={d.id === open} onClick={() => setOpen(d.id)}>
                  {d.label}{d.count ? <b className="mm-badge">{d.count}</b> : null}
                </button>
              </li>
            ))}
          </ul>
          <div className="mm-svc">
            <button type="button" className="mm-svc-toggle" aria-expanded={svc} onClick={() => setSvc(!svc)}>
              {svc ? "▾" : "▸"} Служебное
            </button>
            {svc && <ul>{SERVICE.map((s) => <li key={s} className="muted small">{s}</li>)}</ul>}
          </div>
        </nav>

        <section className="mm-page">
          <h2>{cur.label}</h2>
          <p className="muted small mm-what">{cur.what}</p>
          {open === "me" ? <MePreview /> : <div className="mm-placeholder small muted">Здесь будет «{cur.label}». Вместо: {cur.was}.</div>}
        </section>
      </div>

      <section className="section mm-map">
        <h2>Что куда переезжает</h2>
        <table className="mm-table">
          <thead><tr><th>Было</th><th>Станет</th></tr></thead>
          <tbody>
            {DOORS.map((d) => <tr key={d.id}><td className="muted">{d.was}</td><td>{d.label}</td></tr>)}
            <tr><td className="muted">Очередь, База, Медиатека, Студия (движки)</td><td>Служебное, свёрнуто</td></tr>
            <tr><td className="muted">«Скоро: Редактор, Конвейер, Голоса, Правила»</td><td>убирается</td></tr>
          </tbody>
        </table>
      </section>
    </div>
  );
}

function MePreview() {
  return (
    <div className="mm-me">
      <h3>Оценить черновик <span className="muted small">2</span></h3>
      <ul className="mm-list">
        <li><span className="mm-frame916" /> <span><b>Как я пишу сценарии</b><br /><span className="small muted">черновик 3 · судьи пропустили</span></span>
          <span className="mm-dots">{MARKS.map(([w, c]) => <span key={w} className="mm-dot" style={{ background: c }} title={w} />)}<span className="small">без оценки</span></span></li>
        <li><span className="mm-frame916" /> <span><b>Нарезка пастора: «Вера и страх»</b><br /><span className="small muted">момент 4 из 8</span></span>
          <span className="mm-dots">{MARKS.map(([w, c]) => <span key={w} className="mm-dot" style={{ background: c }} title={w} />)}<span className="small">без оценки</span></span></li>
      </ul>
      <h3>Ответить до монтажа <span className="muted small">1</span></h3>
      <ul className="mm-list">
        <li><span><b>Мой совет: путешествия</b> — брать вставки из интервью или из вашей галереи?</span>
          <span className="mm-btns"><button type="button" className="btn">Из интервью</button><button type="button" className="btn">Из галереи</button></span></li>
      </ul>
      <details className="mm-done">
        <summary className="small muted">Вы уже решили (3) — свёрнуто</summary>
        <ul className="mm-list">
          {MARKS.map(([w, c, t]) => <li key={t}><span className="mm-dot" style={{ background: c }} /> {t} <span className="small muted">— {w}</span></li>)}
        </ul>
      </details>
    </div>
  );
}
