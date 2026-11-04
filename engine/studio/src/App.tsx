// Каркас Студии: меню слева — только рабочие разделы (rules/studio-ui.md), внизу состояние очереди и что появится позже.
import { Link, NavLink, Route, Routes, useLocation } from "react-router-dom";
import { api } from "./api";
import { Help, Pencil } from "./ui/marks";
import { PageGuard, useLoad } from "./ui/useLoad";
import Home from "./pages/Home";
import Videos from "./pages/Videos";
import Studio from "./pages/Studio";
import StylePage from "./pages/StylePage";
import EnginePage from "./pages/EnginePage";
import ProjectPage from "./pages/ProjectPage";
import Base from "./pages/Base";
import Queue from "./pages/Queue";
import Inbox from "./pages/Inbox";
import Media from "./pages/Media";
import Later from "./pages/Later";

const DOORS: { to: string; label: string; help: string }[] = [
  { to: "/", label: "Стол", help: "nav.desk" },
  { to: "/videos", label: "Ролики", help: "nav.videos" },
  { to: "/inbox", label: "Входящие", help: "nav.inbox" },
  { to: "/studio", label: "Студия", help: "nav.studio" },
  { to: "/media", label: "Медиатека", help: "nav.media" },
  { to: "/base", label: "База", help: "nav.base" },
];
const LATER = [
  { to: "/editor", label: "Редактор" }, { to: "/conveyor", label: "Конвейер" },
  { to: "/voices", label: "Голоса" }, { to: "/rules", label: "Правила" },
];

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
          <QueueMark />
          <div className="small muted"><span className="nav-item">Скоро<Help k="nav.later" /></span>
            {LATER.map((l, i) => <span key={l.to}>{i > 0 && ", "}<Link to={l.to}>{l.label}</Link></span>)}</div>
        </div>
      </nav>
      <main className="main">
        <PageGuard resetKey={pathname}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/videos" element={<Videos />} />
          <Route path="/studio" element={<Studio />} />
          <Route path="/studio/engine/:id" element={<EnginePage />} />
          <Route path="/studio/style/:id" element={<StylePage />} />
          <Route path="/studio/project/:id" element={<ProjectPage />} />
          <Route path="/base" element={<Base />} />
          <Route path="/queue" element={<Queue />} />
          <Route path="/inbox" element={<Inbox />} />
          <Route path="/media" element={<Media />} />
          {LATER.map((d) => <Route key={d.to} path={d.to} element={<Later door={d.label} />} />)}
        </Routes>
        </PageGuard>
      </main>
    </div>
  );
}
