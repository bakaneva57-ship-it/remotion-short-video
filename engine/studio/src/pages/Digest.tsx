import { useEffect, useState } from "react";
import { api, type DigestIssue } from "../api";
import { ColorPick, useColors } from "../ui/ColorPick";
import { Help } from "../ui/marks";
import { useLoad } from "../ui/useLoad";
import { FindingsList } from "./Findings";
import "./digest.css";

function dateLabel(date: string) {
  return date.split("-").reverse().join(".");
}

function DigestText({ text }: { text: string }) {
  return <div className="digest-text">{text.split(/\r?\n/).map((line, index) => {
    const heading = line.match(/^#{1,6}\s+(.+)$/);
    const content = (heading?.[1] ?? line).replace(/^\s*[-*+]\s+/, "• ");
    const parts = content.split(/(\[[^\]]+\]\(https?:\/\/[^\s)]+\)|\*\*[^*]+\*\*)/);
    const children = parts.map((part, i) => {
      const link = part.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/);
      if (link) return <a key={i} href={link[2]} target="_blank" rel="noreferrer">{link[1]}</a>;
      if (part.startsWith("**") && part.endsWith("**")) return <strong key={i}>{part.slice(2, -2)}</strong>;
      return part;
    });
    if (heading) return <h3 key={index}>{children}</h3>;
    return content ? <div key={index}>{children}</div> : null;
  })}</div>;
}

type ReachPack = { posts: number; reach: number; networks: Record<string, { posts: number; reach: number }> };
type ReachData = { ok: boolean; pulled?: string; goal_week: number; day: ReachPack; week: ReachPack };
const NET: Record<string, string> = { instagram: "Instagram", tiktok: "TikTok", youtube: "YouTube", threads: "Threads", facebook: "Facebook" };

// 21.11 её просьба: одна главная цифра — охват за неделю против цели
function ReachBlock() {
  const [r, setR] = useState<ReachData | null>(null);
  useEffect(() => { fetch("/api/reach").then((x) => x.json()).then(setR).catch(() => setR(null)); }, []);
  if (!r?.ok) return null;
  const pct = Math.min(100, (r.week.reach / r.goal_week) * 100);
  const fmt = (n: number) => n.toLocaleString("ru-RU");
  return <section className="digest-issue" aria-label="Охват">
    <h2 style={{ margin: 0 }}>Охват за неделю: {fmt(r.week.reach)}</h2>
    <div className="small muted">цель {fmt(r.goal_week)} · {pct.toFixed(1)}% · за сутки {fmt(r.day.reach)} · постов за неделю {r.week.posts}</div>
    <div style={{ height: 8, background: "var(--line, #ddd)", borderRadius: 4, margin: "8px 0" }}><div style={{ width: `${pct}%`, height: 8, borderRadius: 4, background: "currentColor" }} /></div>
    <div className="small">{Object.entries(r.week.networks).sort((a, b) => b[1].reach - a[1].reach).map(([k, v]) => `${NET[k] ?? k}: ${fmt(v.reach)} (${v.posts})`).join(" · ")}</div>
    <div className="small muted">данные Metricool на {r.pulled?.slice(0, 16).replace("T", " ")}</div>
  </section>;
}

export default function Digest() {
  const { data, error, reload } = useLoad(api.digest);
  const { colors, set } = useColors();
  const [latest, ...archive] = data?.items ?? [];
  const [weekly, ...weeklyArchive] = data?.weekly ?? [];
  const issue = (item: DigestIssue, kind = "digest") => {
    const key = `${kind}:${item.date}`;
    return <article className="digest-issue" style={{ backgroundColor: colors[key] }}>
      <header>
        <time dateTime={item.date}>{dateLabel(item.date)}</time>
        <ColorPick value={colors[key]} onPick={(color) => set(key, color)} />
      </header>
      <DigestText text={item.text} />
    </article>;
  };

  return <div className="digest-page">
    <ReachBlock />
    <section aria-labelledby="digest-morning">
      <h2 id="digest-morning">Утренняя сводка <Help k="nav.digest" /></h2>
      {error ? <p role="alert">Сводка не загрузилась. <button type="button" className="kit-link" onClick={reload}>Повторить</button></p>
        : latest ? issue(latest)
        : <p className="muted">{data ? "Первого выпуска пока нет." : "Загружаю сводку…"}</p>}
      {archive.length > 0 && <details className="digest-archive">
        <summary>Архив <span className="muted">{archive.length}</span></summary>
        {archive.map((item) => <details key={item.date} className="digest-archive-item">
          <summary>{dateLabel(item.date)}</summary>
          {issue(item)}
        </details>)}
      </details>}
    </section>
    <section aria-labelledby="digest-weekly">
      <h2 id="digest-weekly">Неделя по площадкам</h2>
      {error ? <p role="alert">Сводка не загрузилась. <button type="button" className="kit-link" onClick={reload}>Повторить</button></p>
        : weekly ? issue(weekly, "weekly")
        : <p className="muted">{data ? "Первого недельного выпуска пока нет." : "Загружаю сводку…"}</p>}
      {weeklyArchive.length > 0 && <details className="digest-archive">
        <summary>Архив недель <span className="muted">{weeklyArchive.length}</span></summary>
        {weeklyArchive.map((item) => <details key={item.date} className="digest-archive-item">
          <summary>Неделя до {dateLabel(item.date)}</summary>
          {issue(item, "weekly")}
        </details>)}
      </details>}
    </section>
    <section aria-labelledby="digest-findings">
      <h2 id="digest-findings">Выводы исследований</h2>
      <FindingsList page="plan" />
    </section>
  </div>;
}
