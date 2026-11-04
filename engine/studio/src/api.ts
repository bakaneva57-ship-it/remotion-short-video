// Обращения к API Студии (engine/factory/api.py). Типы — только то, что использует интерфейс.

export type Frame = { ref: string; n: number; keyframe: string; t_from: number; t_to: number };
export type Style = {
  id: string; name: string; engine: string; author: string; version: number;
  params: Record<string, string>; refs: number; patterns: number; projects: number; frames: Frame[];
};
export type Engine = { id: string; title: string; styles: Style[] };
export type Rule = { id: string; text: string; scope: string; check_spec: string; status: string; proposed: string };
export type Ev = { id: string; type: string; subject: string; time: string; data: Record<string, unknown> };
export type Overview = { stats: Record<string, number | Record<string, number>>; pending_rules: Rule[]; jobs: Ev[]; recent: Ev[] };
export type Ref = { id: string; url: string | null; platform: string; author: string; path: string; frames: Frame[] };
export type Pattern = { id: string; name: string; description: string; status: string; role: string };
export type StyleFull = { style: Style; refs: Ref[]; patterns: Pattern[]; rules: Rule[] };
export type Project = { id: string; name: string; style: string; videos: number };
export type Video = { id: string; title: string; last_version: string | null; feedback: { quote: string; time: string }[] };
export type ProjectFull = { project: Project; videos: Video[] };
export type Hit = { subject: string; label?: string; snip?: string; score?: number; type?: string; time?: string };

async function req<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  if (!r.ok) {
    const body = await r.json().catch(() => ({}));
    throw new Error(body.detail ?? `Ошибка ${r.status}`);
  }
  return r.json() as Promise<T>;
}

export const api = {
  overview: () => req<Overview>("/api/overview"),
  engines: () => req<Engine[]>("/api/engines"),
  style: (id: string) => req<StyleFull>(`/api/styles/${encodeURIComponent(id)}`),
  projects: () => req<Project[]>("/api/projects"),
  project: (id: string) => req<ProjectFull>(`/api/projects/${encodeURIComponent(id)}`),
  search: (q: string, mode: "words" | "meaning") =>
    req<Hit[]>(`/api/search?${new URLSearchParams({ q, mode })}`),
  rules: (status?: string) => req<Rule[]>(`/api/rules${status ? `?status=${status}` : ""}`),
  decide: (id: string, decision: "approve" | "reject", reason = "") =>
    req<{ event: string }>(`/api/rules/${encodeURIComponent(id)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ decision, reason }),
    }),
  jobs: () => req<{ waiting: { id: string; step: string; args: string[] }[]; recent: Ev[] }>("/api/jobs"),
};

export const img = (path: string) => `/base/${path}`;
