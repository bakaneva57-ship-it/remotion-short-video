// Каркас Студии: меню слева — только рабочие разделы (rules/studio-ui.md), внизу состояние очереди и что появится позже.
import { useEffect, useState } from "react";
import { Link, Navigate, NavLink, Route, Routes, useLocation } from "react-router-dom";
import { api } from "./api";
import { Help, Pencil } from "./ui/marks";
import { PageGuard, useLoad } from "./ui/useLoad";
import Home from "./pages/Home";
import Videos from "./pages/Videos";
import Ready from "./pages/Ready";
import Studio from "./pages/Studio";
import StylePage from "./pages/StylePage";
import VideoReview from "./pages/VideoReview";
import EnginePage from "./pages/EnginePage";
import ProjectPage from "./pages/ProjectPage";
import Base from "./pages/Base";
import Queue from "./pages/Queue";
import Inbox from "./pages/Inbox";
import Media from "./pages/Media";
import YouTube from "./pages/YouTube";
import Clips from "./pages/Clips";
import ForYou from "./pages/ForYou";
import MenuMockup from "./pages/MenuMockup";
import Threads from "./pages/Threads";
import Telegram from "./pages/Telegram";
import { WaitingMark } from "./ui/ReplyStatus";
import Research from "./pages/Research";
import Uniq from "./pages/Uniq";
import Carousels from "./pages/Carousels";
import Instagram from "./pages/Instagram";
import Plan from "./pages/Plan";
import Publishing from "./pages/Publishing";
import Digest from "./pages/Digest";
import Board from "./pages/Board";
import { IdeaBubble } from "./ui/IdeaBubble";
import Styles from "./pages/Styles";
import Analytics from "./pages/Analytics";

const DOORS: { to: string; label: string; help: string }[] = [
  { to: "/", label: "Мне", help: "nav.me" },
  { to: "/digest", label: "Сводка", help: "nav.digest" },
  { to: "/analytics", label: "Аналитика", help: "nav.digest" },
  { to: "/ready", label: "Готовые", help: "nav.talk" },
  { to: "/youtube", label: "YouTube", help: "yt.page" },
  { to: "/clips", label: "Нарезки", help: "nav.clips" },
  { to: "/studio", label: "Студия", help: "nav.styles" },
  { to: "/inbox", label: "Загрузить", help: "nav.upload" },
  { to: "/plan", label: "План", help: "nav.plan" },
  { to: "/threads", label: "Threads", help: "nav.plan" },
  { to: "/telegram", label: "Telegram", help: "nav.plan" },
  { to: "/research", label: "Исследования", help: "nav.plan" },
  { to: "/instagram", label: "Instagram", help: "nav.plan" },
  { to: "/publishing", label: "Выкладка", help: "nav.plan" },
  { to: "/carousels", label: "Карусели", help: "nav.plan" },
  { to: "/uniq", label: "Уникализация", help: "nav.plan" },
  { to: "/board", label: "Задачи и идеи", help: "nav.board" },
];
// Служебное (решение 11.11): ей не нужно каждый день — свёрнуто внизу меню
const SERVICE = [
  { to: "/desk", label: "Стол" }, { to: "/queue", label: "Очередь" },
  { to: "/base", label: "База" }, { to: "/media", label: "Медиатека" }, { to: "/studio", label: "Движки" },
];

// Студия обновилась, а вкладка открыта давно: одностраничное приложение само не перезагружается — показываем плашку.
function UpdateBar() {
  const [stale, setStale] = useState(false);
  useEffect(() => {
    const mine = [...document.scripts].map((s) => s.src.match(/assets\/(index-[\w-]+\.js)/)?.[1]).find(Boolean);
    if (!mine) return;  // режим разработки (vite) — сборки нет
    const check = () => fetch("/api/build").then((r) => r.json()).then((b) => setStale(!!b.build && b.build !== mine), () => {});
    const t = setInterval(check, 30000);
    window.addEventListener("focus", check);
    return () => { clearInterval(t); window.removeEventListener("focus", check); };
  }, []);
  if (!stale) return null;
  return (
    <div className="update-bar" role="status">
      Студия обновилась — обновите страницу, чтобы увидеть новое.
      <button onClick={() => location.reload()}>Обновить</button>
    </div>
  );
}

function QueueMark() {
  const { data } = useLoad(api.jobs);
  const waiting = data?.waiting.length ?? 0;
  return (
    <span className="nav-item">
      <Link to="/queue" className="queue-mark small">Очередь: {data ? (waiting ? `ждут ${waiting}` : "пусто") : "…"}</Link>
      <Help k="nav.queue" />
    </span>
  );
}

function ReplyCount() {
  const { data, reload } = useLoad(api.meWaiting);
  useEffect(() => {  // «Посмотрела» на странице «Мне» → счётчик в меню сразу меньше
    window.addEventListener("me-changed", reload);
    // 16.11 её правка: «красной двойкой висит процесс, который уже передан» — счётчик видел только «Посмотрела» на «Мне»;
    // теперь сам раз в 20 с и при переходе по страницам (оценки и заказы со страницы ролика)
    const t = setInterval(reload, 20000);
    return () => { window.removeEventListener("me-changed", reload); clearInterval(t); };
  }, [reload]);
  return data?.waiting != null ? <Link className="nav-replies" to="/#waiting"><WaitingMark count={data.waiting} /></Link> : null;
}

export default function App() {
  const { pathname } = useLocation();
  return (
    <div className="shell">
      <nav className="nav" aria-label="Разделы">
        <div className="nav-title">Студия завода</div>
        <ReplyCount />
        <ul>
          {DOORS.map((d) => (
            <li key={d.to} className="nav-item">
              <NavLink to={d.to} end={d.to === "/"}>
                {({ isActive }) => <>{isActive ? <Pencil>{d.label}</Pencil> : d.label}</>}
              </NavLink>
              <Help k={d.help} />
            </li>
          ))}
        </ul>
        <div className="nav-foot">
          <details className="nav-svc" open={SERVICE.some((l) => pathname.startsWith(l.to))}>
            <summary className="small muted">Служебное</summary>
            <ul>{SERVICE.map((l) => <li key={l.to}><NavLink to={l.to} className="small">{l.label}</NavLink></li>)}</ul>
            <QueueMark />
          </details>
        </div>
      </nav>
      <main className="main">
        <UpdateBar />
        <PageGuard resetKey={pathname}>
        <Routes>
          <Route path="/" element={<ForYou />} />
          <Route path="/digest" element={<Digest />} />
          <Route path="/analytics" element={<Analytics />} />
          <Route path="/desk" element={<Home />} />
          <Route path="/styles" element={<Styles />} />
          <Route path="/plan" element={<Plan />} />
          <Route path="/threads" element={<Threads />} />
          <Route path="/telegram" element={<Telegram />} />
          <Route path="/photos" element={<Navigate to="/carousels#carousel-photos" replace />} />
          <Route path="/research" element={<Research />} />
          <Route path="/uniq" element={<Uniq />} />
          <Route path="/instagram" element={<Instagram />} />
          <Route path="/publishing" element={<Publishing />} />
          <Route path="/carousels" element={<Carousels />} />
          <Route path="/videos" element={<Videos />} />
          <Route path="/ready" element={<Ready />} />
          <Route path="/studio" element={<Studio />} />
          <Route path="/studio/engine/:id" element={<EnginePage />} />
          <Route path="/studio/style/:id" element={<StylePage />} />
          <Route path="/studio/project/:id" element={<ProjectPage />} />
          <Route path="/video/:id" element={<VideoReview />} />
          <Route path="/base" element={<Base />} />
          <Route path="/me" element={<ForYou />} />
          <Route path="/queue" element={<Queue />} />
          <Route path="/inbox" element={<Inbox />} />
          <Route path="/media" element={<Media />} />
          <Route path="/youtube" element={<YouTube />} />
          <Route path="/clips" element={<Clips />} />
          <Route path="/board" element={<Board />} />
          <Route path="/mockup-menu" element={<MenuMockup />} />
        </Routes>
        </PageGuard>
      </main>
      <IdeaBubble />
    </div>
  );
}
