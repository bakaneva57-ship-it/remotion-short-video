// Каркас Студии: меню слева — только рабочие разделы (rules/studio-ui.md), внизу состояние очереди и что появится позже.
import { useEffect, useState } from "react";
import { Link, NavLink, Route, Routes, useLocation } from "react-router-dom";
import { api } from "./api";
import { Help, Pencil } from "./ui/marks";
import { PageGuard, useLoad } from "./ui/useLoad";
import Home from "./pages/Home";
import Videos from "./pages/Videos";
import Studio from "./pages/Studio";
import StylePage from "./pages/StylePage";
import VideoReview from "./pages/VideoReview";
import EnginePage from "./pages/EnginePage";
import ProjectPage from "./pages/ProjectPage";
import Base from "./pages/Base";
import Queue from "./pages/Queue";
import Inbox from "./pages/Inbox";
import Media from "./pages/Media";
import Later from "./pages/Later";
import YouTube from "./pages/YouTube";
import Clips from "./pages/Clips";
import ForYou from "./pages/ForYou";
import MenuMockup from "./pages/MenuMockup";

const DOORS: { to: string; label: string; help: string }[] = [
  { to: "/", label: "Стол", help: "nav.desk" },
  { to: "/videos", label: "Ролики", help: "nav.videos" },
  { to: "/inbox", label: "Входящие", help: "nav.inbox" },
  { to: "/studio", label: "Студия", help: "nav.studio" },
  { to: "/youtube", label: "YouTube", help: "nav.youtube" },
  { to: "/clips", label: "Нарезка", help: "nav.clips" },
  { to: "/media", label: "Медиатека", help: "nav.media" },
  { to: "/base", label: "База", help: "nav.base" },
];
const LATER = [
  { to: "/editor", label: "Редактор" }, { to: "/conveyor", label: "Конвейер" },
  { to: "/voices", label: "Голоса" }, { to: "/rules", label: "Правила" },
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

function ForYouMark() {
  const { data } = useLoad(api.me);
  const n = data?.count ?? 0;
  return <Link to="/me" className="queue-mark small">Тебе: {data ? (n ? <b className="you-badge">{n}</b> : "пусто") : "…"}</Link>;
}

export default function App() {
  const { pathname } = useLocation();
  return (
    <div className="shell">
      <nav className="nav" aria-label="Разделы">
        <div className="nav-title">Студия завода</div>
        <ul>
          {DOORS.map((d) => (
            <li key={d.to} className="nav-item">
              <NavLink to={d.to} end={d.to === "/"}>
                {({ isActive }) => (isActive ? <Pencil>{d.label}</Pencil> : d.label)}
              </NavLink>
              <Help k={d.help} />
            </li>
          ))}
        </ul>
        <div className="nav-foot">
          <Link to="/mockup-menu" className="queue-mark small"><b>Макет меню — посмотреть</b></Link>
          <ForYouMark />
          <QueueMark />
          <div className="small muted"><span className="nav-item">Скоро<Help k="nav.later" /></span>
            {LATER.map((l, i) => <span key={l.to}>{i > 0 && ", "}<Link to={l.to}>{l.label}</Link></span>)}</div>
        </div>
      </nav>
      <main className="main">
        <UpdateBar />
        <PageGuard resetKey={pathname}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/videos" element={<Videos />} />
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
          <Route path="/mockup-menu" element={<MenuMockup />} />
          {LATER.map((d) => <Route key={d.to} path={d.to} element={<Later door={d.label} />} />)}
        </Routes>
        </PageGuard>
      </main>
    </div>
  );
}
