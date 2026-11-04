// Каркас Студии: меню слева (двери) и страницы. Разделы следующих этапов честно показывают, что в них будет.
import { NavLink, Route, Routes } from "react-router-dom";
import { Pencil } from "./ui/marks";
import Home from "./pages/Home";
import Studio from "./pages/Studio";
import StylePage from "./pages/StylePage";
import ProjectPage from "./pages/ProjectPage";
import Base from "./pages/Base";
import Queue from "./pages/Queue";
import Inbox from "./pages/Inbox";
import Media from "./pages/Media";
import Later from "./pages/Later";

const DOORS: { to: string; label: string; later?: string }[] = [
  { to: "/", label: "Главная" },
  { to: "/inbox", label: "Входящие" },
  { to: "/studio", label: "Студия" },
  { to: "/editor", label: "Редактор", later: "Е" },
  { to: "/conveyor", label: "Конвейер", later: "Ж" },
  { to: "/base", label: "База" },
  { to: "/voices", label: "Голоса", later: "З" },
  { to: "/media", label: "Медиатека" },
  { to: "/queue", label: "Очередь" },
  { to: "/rules", label: "Правила", later: "Д" },
];

export default function App() {
  return (
    <div className="shell">
      <nav className="nav" aria-label="Разделы">
        <div className="nav-title">
          Студия завода
          <small>своё пространство</small>
        </div>
        <ul>
          {DOORS.map((d) => (
            <li key={d.to}>
              <NavLink to={d.to} end={d.to === "/"} className={d.later ? "later" : undefined}>
                {({ isActive }) => (isActive ? <Pencil>{d.label}</Pencil> : d.label)}
              </NavLink>
            </li>
          ))}
        </ul>
      </nav>
      <main className="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/studio" element={<Studio />} />
          <Route path="/studio/style/:id" element={<StylePage />} />
          <Route path="/studio/project/:id" element={<ProjectPage />} />
          <Route path="/base" element={<Base />} />
          <Route path="/queue" element={<Queue />} />
          <Route path="/inbox" element={<Inbox />} />
          <Route path="/media" element={<Media />} />
          {DOORS.filter((d) => d.later).map((d) => (
            <Route key={d.to} path={d.to} element={<Later door={d.label} />} />
          ))}
        </Routes>
      </main>
    </div>
  );
}
