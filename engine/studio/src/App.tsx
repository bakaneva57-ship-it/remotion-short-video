// Каркас Студии: меню слева — только рабочие разделы (rules/studio-ui.md), внизу состояние очереди и что появится позже.
import { Link, NavLink, Route, Routes } from "react-router-dom";
import { api } from "./api";
import { Pencil } from "./ui/marks";
import { useLoad } from "./ui/useLoad";
import Home from "./pages/Home";
import Videos from "./pages/Videos";
import Studio from "./pages/Studio";
import StylePage from "./pages/StylePage";
import ProjectPage from "./pages/ProjectPage";
import Base from "./pages/Base";
import Queue from "./pages/Queue";
import Inbox from "./pages/Inbox";
import Media from "./pages/Media";
import Later from "./pages/Later";

const DOORS: { to: string; label: string }[] = [
  { to: "/", label: "Стол" },
  { to: "/videos", label: "Ролики" },
  { to: "/inbox", label: "Входящие" },
  { to: "/studio", label: "Стили" },
  { to: "/media", label: "Медиатека" },
  { to: "/base", label: "База" },
];
const LATER = [
  { to: "/editor", label: "Редактор" }, { to: "/conveyor", label: "Конвейер" },
  { to: "/voices", label: "Голоса" }, { to: "/rules", label: "Правила" },
];

function QueueMark() {
  const { data } = useLoad(api.jobs);
  const waiting = data?.waiting.length ?? 0;
  return (
    <Link to="/queue" className="queue-mark small">
      Очередь: {data ? (waiting ? `ждут ${waiting}` : "пусто") : "…"}
    </Link>
  );
}

export default function App() {
  return (
    <div className="shell">
      <nav className="nav" aria-label="Разделы">
        <div className="nav-title">Студия завода</div>
        <ul>
          {DOORS.map((d) => (
            <li key={d.to}>
              <NavLink to={d.to} end={d.to === "/"}>
                {({ isActive }) => (isActive ? <Pencil>{d.label}</Pencil> : d.label)}
              </NavLink>
            </li>
          ))}
        </ul>
        <div className="nav-foot">
          <QueueMark />
          <p className="small muted">Скоро: {LATER.map((l, i) => <span key={l.to}>{i > 0 && ", "}<Link to={l.to}>{l.label}</Link></span>)}</p>
        </div>
      </nav>
      <main className="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/videos" element={<Videos />} />
          <Route path="/studio" element={<Studio />} />
          <Route path="/studio/style/:id" element={<StylePage />} />
          <Route path="/studio/project/:id" element={<ProjectPage />} />
          <Route path="/base" element={<Base />} />
          <Route path="/queue" element={<Queue />} />
          <Route path="/inbox" element={<Inbox />} />
          <Route path="/media" element={<Media />} />
          {LATER.map((d) => <Route key={d.to} path={d.to} element={<Later door={d.label} />} />)}
        </Routes>
      </main>
    </div>
  );
}
