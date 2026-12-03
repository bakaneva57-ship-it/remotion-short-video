import type { ReplyState } from "./ui/ReplyStatus";
export type CarouselStructure = "story" | "mistake" | "myth";
// Обращения к API Студии (engine/factory/api.py). Типы — только то, что использует интерфейс.

export type PlanTask = { id: string; title: string; said: string; quote: string; status: "queue" | "work" | "wait" | "done" | "later" | "dropped" | "todo"; plain?: string; kind?: string; ref?: string; board?: string; done_when?: string; stage?: string; internal?: boolean; note?: string; ask?: string; answers?: { time: string; text: string }[]; done_at?: string; reply_status?: ReplyState | null; closed_where?: string; merged_into?: string; deferred_reason?: string };
export type PlanColumn = { id: string; name: string; sub?: string; color: string };
export type PlanData = { focus: { date: string; title: string; why: string }; days: { date: string; plan?: string[]; done?: string[]; tomorrow?: string; focus?: string }[]; week?: { marks: Record<string, { reached?: boolean | null; you?: string; key?: string }>; summary: Record<string, string> }; columns?: PlanColumn[];
  stages?: { k: string; t: string; done_when: string; s: "done" | "now" | "next" }[];
  tasks: PlanTask[]; goals: { title: string; progress: number; note: string }[] };
export type MeTask = { kind: string; key: string; title: string; video?: string; link: string; time: string; path?: string;
  subject?: string; at?: number | null; choices?: string[]; file?: string | null; options?: { label: string; url: string | null }[] };
export type Frame = { ref: string; n: number; keyframe: string; t_from: number; t_to: number };
export type Style = {
  id: string; name: string; engine: string; author: string; version: number;
  params: Record<string, string>; refs: number; patterns: number; projects: number; frames: Frame[];
};
export type EngineCard = { id: string; name: string; status: string; how: string; tools: string[]; projects: string[];
  styles: number; videos: number; frames: Frame[] };
export type StyleCard = Style & { videos: number };
export type EngineFull = { engine: EngineCard; styles: StyleCard[]; projects: { id: string; name: string; videos: number }[] };
export type Rule = { id: string; text: string; scope: string; check_spec: string; status: string; proposed: string };
export type Ev = { id: string; type: string; subject: string; time: string; data: Record<string, unknown> };
export type Overview = { stats: Record<string, number | Record<string, number>>; pending_rules: Rule[]; jobs: Ev[]; recent: Ev[] };
export type ReadingNumbers = { captions_per_10s: number | null; caption_words_avg: number | null; caption_hold_avg_s: number | null;
  caption_zone: string | null; typing_share: number | null; face_share: number | null; cuts_on_beat_share: number | null };
export type Reading = { duration: number; numbers: ReadingNumbers; beats: number[]; cuts: number[];
  faces: { from: number; to: number }[]; captions: { from: number; to: number; s: string; typing: boolean }[] };
export type Ref = { id: string; url: string | null; platform: string; author: string; path: string; frames: Frame[]; reading?: Reading | null; creative?: Creative | null };
export type Creative = { summary?: string; hook: string; script: string; visual: string[]; why: string[]; take: string[] };
export type Pattern = { id: string; name: string; description: string; status: string; role: string };
export type StyleFull = {
  style: Style; engine: { id: string; name: string } | null; recipe: { label: string; text: string }[];
  numbers: { refs_analyzed: number; shots: number; avg_shot: number | null; camera: Record<string, number>; refs_read: number; reading: ReadingNumbers | null };
  refs: (Ref & { shots: number })[]; patterns: Pattern[]; rules: Rule[];
  factory_rules: { id: string; text: string }[];
  docs: { doc: string; topic: string; sections: { title: string; text: string }[] }[];
  videos: (VideoRow & { feedback_list: Comment[] })[];
};
export type Comment = { event: string; kind: string; quote: string; time: string; timecode: string | null; done: string | null; trail?: { status: "waiting" | "working" | "applied" | "rejected"; what: string; in_version: string | null; resolved: string | null };
  at?: number | null; target?: string | Target | null };
export type Target = { kind: "insert" | "caption" | "window"; n?: number; from: number; to: number; label: string };
export type Timeline = { version: string | null; has_plan: boolean; duration: number | null;
  captions: { from: number; to: number; accent: boolean; text: string }[];
  inserts: { n: number; from: number; to: number; kind: string; kind_name: string; label: string }[];
  windows: { from: number; to: number; kind: string; label: string }[]; music: { name: string; volume: number } | null;
  comments: { event: string; at: number | null; quote: string; target: Target | null }[];
  questions: { id: string; at: number; to: number | null; text: string; kind: string; answered: boolean }[] };
export type VideoFull = { video: VideoRow; versions: { version: string; kind: string; time: string; url: string | null }[]; feedback: Comment[] };
export type Project = { id: string; name: string; style: string; videos: number };
export type UploadFile = { name: string; size: number; seconds: number; state: string; text: string };
export type UploadBatch = { batch: string; files: UploadFile[]; footage: string; eta: string | null; left_min: number };
export type Video = { id: string; title: string; last_version: string | null; feedback: { quote: string; time: string }[] };
export type ProjectFull = { project: Project; videos: Video[] };
export type Folder = { name: string; path: string; videos: number; in_cloud: number; changed: string };
export type Fetched = { id: string; url: string | null; platform: string; author: string; time: string; keyframe: string | null };
export type Inbox = { incoming: string; folders: Folder[]; fetched: Fetched[]; footage: Ev[] };
export type Insert = { id: number; name: string; url: string; when: string; tags: string[]; duration: number | null; orientation: string;
  flags: string[]; source: string };
export type Font = { name: string; family: string; url: string };
export type Media = { inserts: { category: string; items: Insert[] }[]; fonts: Font[]; refs: (Ref & { shots: number })[]; persona: number };
export type Queued = { task: string };
export type VideoRow = { id: string; title: string; project: string; project_name: string; last_version: string | null;
  format?: string; reference?: string; review_status?: string; review_note?: string;
  changed: string | null; feedback: number; last_feedback: string | null; about?: string; status?: string; cover?: string | null;
  judges?: Judges | null; questions?: Question[]; font?: string | null; mark?: VideoMarkId | null; file?: string | null; final?: string | null; hidden?: boolean; work?: Work | null; unsent?: string[]; open_notes?: number; style?: { id: string; name: string } | null };
export type VideoMarkId = "best" | "good" | "ok" | "redo" | "meh" | "drop";
export type WorkStep = { stage: string; name: string; state: "done" | "now" | "next" };
export type Work = { request: string; requested: string; kind: string; items: number; stage: string; stage_name: string; note: string;
  updated: string | null; eta: string | null; overdue: boolean; steps: WorkStep[]; claude_alive: boolean };
export type ClipNote = { id: string; text: string; time: string; status: "waiting" | "working" | "applied" | "rejected"; what: string; version: string | null; resolved: string | null };
export type WorkState = { work: Work | null; unsent: string[]; claude_alive: boolean };
export type InsertOption = { src: string; label?: string; why?: string; url: string | null };
export type FontPick = { name: string; family: string; url: string | null; source: string; cyrillic: boolean };
export type Judges = { version: string; checker: number | null; taste: number | null; total: number | null; verdict: string; rounds: number; notes: string };
export type Question = { id: string; text: string; time: string; answer: string | null; at?: number | null; to?: number | null;
  kind?: string; options?: InsertOption[]; pick?: number | null; subject: string; choices?: string[]; reply_status?: ReplyState | null };
export type YtItem = {
  playback_url?: string | null;
  ref: string; url: string; author: string; title: string | null; duration: number | null; added: string; thumb: string | null;
  analyzed: boolean; shots: number | null; avg_shot: number | null; median_shot: number | null; face_share: number | null;
  camera: Record<string, number>; reading: ReadingNumbers | null; cuts: number[];
  frames: Frame[];
  subtitles: boolean;
};
export type YtShelf = { items: YtItem[]; projects?: { video: VideoRow; reference: YtItem | null }[]; downloads: Download[]; work: Work | null };
export type Clip = {
  id: string; n: number; t_from: number; t_to: number; length: number; hook: string; thesis?: string; titles?: string[]; end: string; scores: Record<string, number>;
  total: number; quote: string; has_quote: boolean; risk: string; verdict: "take" | "skip" | "later" | null; comment: string; decided: string | null; draft: string | null; final: string | null; variants: { name: string; url: string }[]; uploads: string[]; stages: { text: boolean; inserts: boolean; build: boolean }; mark: "new" | "wip" | "ready" | "problem" | null; styles: Record<string, { name: string; look: string; motion: string }>; inserts: { at: string; phrase: string; idea: string; image: string; prompt: string }[];
};
export type MontageParams = { small_size: number; big_scale: number; red_share: number; inserts: Record<string, { from?: number; len?: number; trim_in?: number }> };
export type Montage = { params: MontageParams; inserts: { file: string; from: number; to: number; len: number; trim_in: number; score: number }[]; status: { state: string; text: string; pct: number } };
export type ClipSource = { id: string; title: string; channel: string; url: string; duration: number; thumb: string | null; clips: Clip[]; work: Work | null; format?: string };
export type Download = { url: string; state: string; time: string | null; error?: string | null; ref?: string; shots?: number; keyframe?: string | null };
export type Desk = {
  videos: VideoRow[]; pending_rules: Rule[]; failed: { id: string; step: string; time: string; error: string }[];
  running: { step: string; time: string }[]; waiting: { id: string; step: string; args: string[] }[];
  unanalyzed: { id: string; author: string; platform: string }[]; base: Record<string, number>;
};
export type ProjectVideos = Project & { videos: VideoRow[] };
export type Hit = { subject: string; label?: string; snip?: string; score?: number; type?: string; time?: string };

// Ответ 402: платный шаг, в очередь ничего не ушло — страница показывает кнопку подтверждения траты.
export class SpendNeeded extends Error {}

type CodexQueue = {
  running: { name: string; started: string | null }[];
  queued: number;
  recent: { name: string; status: "done" | "failed"; finished: string; exit: string | null }[];
};

export type PublishedEntry = { key: string; date: string; nets: string[]; text: string };
export type ScheduledPost = { id: number; date: string; text: string; networks: string[]; status: string; draft: boolean; type: string };
export type PublishingData = { published: PublishedEntry[]; scheduled: { posts: ScheduledPost[]; fetched: string; brand_id?: number; timezone?: string } };

async function req<T>(url: string, init?: RequestInit): Promise<T> {
  // 17.11: при перезапуске Студии (секунды) запрос падал «Load failed» — чтения повторяем до 4 раз с паузой
  let r: Response | undefined;
  const reads = !init?.method || init.method === "GET";
  for (let i = 0; ; i++) {
    const timeout = reads && !init?.signal ? AbortSignal.timeout(30_000) : undefined;
    try {
      r = await fetch(url, timeout ? { ...init, signal: timeout } : init);
      break;
    } catch (e) {
      if (timeout?.aborted) throw new Error("Студия не ответила за 30 секунд");
      if (!reads || i >= 3 || init?.signal?.aborted) throw e;
      await new Promise((ok) => setTimeout(ok, 1500));
    }
  }
  if (!r.ok) {
    const body = await r.json().catch(() => ({}));
    if (r.status === 402) throw new SpendNeeded(body.spend ?? "Нужно подтвердить трату");
    throw new Error(typeof body.detail === "string" ? body.detail : body.detail ? JSON.stringify(body.detail) : `Ошибка ${r.status}`);
  }
  return r.json() as Promise<T>;
}

const post = <T,>(url: string, body: unknown) =>
  req<T>(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export type CarouselPublished = { account: string; media_id: string; permalink: string; posted: string; measures: { label: string; day: number | null; time: string; metrics: Record<string, number> }[] };
export type Carousel = { questions?: Question[]; editorial_decision?: "accepted" | "taken_in_work" | "preview" | null; manual_edits?: number; versions?: { dir: string; time: number; slides: string[] }[]; published?: CarouselPublished | null; origin?: { permalink: string; views: number | null; measured: string; trial_status: string; selection: string } | null; review?: { required: boolean; allowed: boolean; revision: string; verdict: string; technical_passed?: boolean; blockers?: string[]; taste_score?: number | null; criteria?: Record<string, { score: number; reason: string }>; reviewer?: string }; id: string; project: string; name: string; title: string; slides: string[]; notes: { id: string; text: string; time: string; status?: string; what?: string; resolved?: string | null; who?: string | null }[] };
export type PlanItem = { id: string; at: number; phrase: string; context?: string; scene: string; why: string; file?: string; url?: string;
  source?: string; verdict?: "yes" | "no" | "own" | null; own?: string };
export type CapSettings = { exists: boolean; size: number; font: string; fonts: Record<string, string>; y?: number; status: { state: string; text: string; pct: number } | null };

export type InstaReel = { id: string; permalink: string; posted: string; caption: string; pulled: string;
  views?: number; reach?: number; saved?: number; shares?: number; likes?: number; comments?: number;
  ig_reels_avg_watch_time?: number; reels_skip_rate?: number };

export type RecipeContext = { id: string; topic: string; reference: string; author: string; mechanism: string };
export type DailyRecipe = { date: string; measured: string; note: string; cards: {
  id: string; url: string; author: string; title: string; views: number; ratio: number; posted?: string;
  measured: string; mechanism: string; why: string; topics: string[]; analysis: string; selected_topic: number | null; comments?: { time: string; text: string }[];
}[] };

function notifyMe<T>(result: T): T {
  window.dispatchEvent(new Event("me-changed"));
  return result;
}

export const api = {
  instaShoot: () => req<any>("/api/instagram/shoot"),
  dailyRecipe: () => req<DailyRecipe>("/api/instagram/recipe"),
  recipeComment: (id: string, text: string) => post<{ time: string; text: string }>(`/api/instagram/recipe/${encodeURIComponent(id)}/comment`, { text }),
  recipeFilmed: (id: string, topic: number) => post<{ ok: boolean; upload_url: string; context: RecipeContext }>(`/api/instagram/recipe/${encodeURIComponent(id)}/filmed`, { topic }),
  recipeContext: (id: string) => req<RecipeContext>(`/api/instagram/recipe/${encodeURIComponent(id)}/context`),
  insertsPlan: (id: string) => req<{ items: PlanItem[]; total: number; decided: number; exists: boolean; norm?: { duration: number; need: number | null; sample?: string } | null }>(`/api/videos/${encodeURIComponent(id)}/inserts-plan`),
  insertPick: (id: string, item: string, verdict: string, text = "") => post<{ ok: boolean }>(`/api/videos/${encodeURIComponent(id)}/inserts-plan/${encodeURIComponent(item)}`, { verdict, text }),
  reelPackage: (id: string) => req<{ caption?: string; music?: string; music_why?: string;
    visual_review?: { title: string; summary: string; points: string[]; limitation: string; next_hook?: string };
    script?: { title: string; status: string; sections: { title: string; paragraphs: string[] }[]; sources: { id: string; title: string; url: string }[] }
  }>(`/api/videos/${encodeURIComponent(id)}/package`),
  captions: (id: string) => req<CapSettings>(`/api/videos/${encodeURIComponent(id)}/captions`),
  setCaptions: (id: string, size: number, font: string, y?: number) => post<{ started: boolean }>(`/api/videos/${encodeURIComponent(id)}/captions`, { size, font, y }),
  overview: () => req<Overview>("/api/overview"),
  engines: () => req<EngineCard[]>("/api/engines"),
  engine: (id: string) => req<EngineFull>(`/api/engines/${encodeURIComponent(id)}`),
  styles: () => req<{ id: string; name: string; engine: string | null; videos?: number; cover?: string | null; format?: string; color?: string | null }[]>("/api/styles"),
  style: (id: string) => req<StyleFull>(`/api/styles/${encodeURIComponent(id)}`),
  projects: () => req<Project[]>("/api/projects"),
  uploads: (project: string) => req<{ project: string; batches: UploadBatch[] }>(`/api/uploads?project=${encodeURIComponent(project)}`),
  processBatch: (project: string, batch: string) => post<{ tasks: number; work: string }>("/api/uploads/process", { project, batch }),
  // файл потоком с ходом загрузки (fetch не даёт прогресс отправки — XHR)
  uploadFile: (project: string, file: File, onProgress: (share: number) => void, recipe = "") => new Promise<{ batch: string; file: string }>((ok, fail) => {
    const x = new XMLHttpRequest();
    x.open("POST", `/api/upload?project=${encodeURIComponent(project)}&name=${encodeURIComponent(file.name)}${recipe ? `&recipe=${encodeURIComponent(recipe)}` : ""}`);
    x.upload.onprogress = (e) => e.lengthComputable && onProgress(e.loaded / e.total);
    x.onload = () => (x.status < 300 ? ok(JSON.parse(x.responseText)) : fail(new Error(JSON.parse(x.responseText || "{}").detail ?? `ошибка ${x.status}`)));
    x.onerror = () => fail(new Error("связь со Студией прервалась"));
    x.send(file);
  }),
  project: (id: string) => req<ProjectFull>(`/api/projects/${encodeURIComponent(id)}`),
  search: (q: string, mode: "words" | "meaning") =>
    req<Hit[]>(`/api/search?${new URLSearchParams({ q, mode })}`),
  rules: (status?: string) => req<Rule[]>(`/api/rules${status ? `?status=${status}` : ""}`),
  decide: (id: string, decision: "approve" | "reject", reason = "") =>
    post<{ event: string }>(`/api/rules/${encodeURIComponent(id)}`, { decision, reason }),
  codexQueue: () => req<CodexQueue>("/api/codex-queue", { cache: "no-store" }),
  meWaiting: () => req<{ waiting: number; tasks: MeTask[] }>("/api/me/waiting"),
  me: () => req<{ count: number; waiting?: number; tasks: MeTask[]; done: { key: string; time: string; video: string; what: string }[] }>("/api/me"),
  plan: () => req<PlanData>("/api/plan"),
  carousels: () => req<Carousel[]>("/api/carousels"),
  carouselPublish: (project: string, name: string, permalink: string) => post<{ published: CarouselPublished }>(`/api/carousels/${project}/${name}/publish`, { permalink }),
  carouselNote: (project: string, name: string, text: string) => post<{ event: string }>(`/api/carousels/${project}/${name}/notes`, { text }),
  threads: () => req<ThreadsData>("/api/threads"),
  research: () => req<{ file: string; title: string; date: string; words: number; for_her: boolean }[]>("/api/research"),
  researchNotes: (f: string) => req<{ id: string; time: string; text: string }[]>(`/api/research/notes/${encodeURIComponent(f)}`),
  researchNote: (f: string, text: string) => post<{ event: string }>(`/api/research/notes/${encodeURIComponent(f)}`, { text }),
  researchDoc: (f: string) => req<{ file: string; html: string }>(`/api/research/doc/${encodeURIComponent(f)}`),
  photoPick: () => req<{ candidates: string[]; picked: string[]; rejected: string[] }>("/api/photo-pick"),
  photoPickSet: (file: string, mark: "picked" | "rejected" | "none") => post<{ ok: boolean; picked: number }>("/api/photo-pick", { file, mark }),
  telegram: () => req<{ channel: string; posts: TgPost[] }>("/api/telegram"),
  telegramSet: (id: string, body: { status?: TgPost["status"]; text?: string; before?: string; note?: string }) => post<{ ok: boolean; event: string | null; post: TgPost }>(`/api/telegram/post/${encodeURIComponent(id)}`, body),
  digest: () => req<{ items: DigestIssue[]; weekly: DigestIssue[] }>("/api/digest"),
  analytics: () => req<{ weeks: any[] }>("/api/analytics"),
  findingIdea: (text: string) => post<{ ok: boolean; id: string }>("/api/findings/idea", { text }),
  findingStructure: (id: string, structure: CarouselStructure) =>
    post<{ ok: boolean; structure: CarouselStructure }>(`/api/findings/${encodeURIComponent(id)}/structure`, { structure }),
  findingApprove: (id: string) => post<{ work: string }>(`/api/findings/${id}/approve`, {}),
  findings: () => req<{ items: { id: string; date: string; kind: string; section?: string; structure?: CarouselStructure | null; waiting_for_answer?: boolean; reply_status?: ReplyState | null; approved?: string; running?: boolean; result?: string; title: string; task?: string; points: string[]; take?: string[]; odds?: string; ask?: string; file?: string; page?: string; answers?: { time: string; text: string }[] }[] }>("/api/findings"),
  cdChat: () => req<{ busy: boolean; messages: { who: "me" | "cd"; text: string; time: string; card?: string }[] }>("/api/cd/chat"),
  cdSend: (text: string, card = "") => req<{ ok: boolean }>("/api/cd/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ text, card }) }),
  uniqMark: (video: string, variant: string, mark: string) => req<{ ok: boolean }>("/api/uniq/mark", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ video, variant, mark }) }),
  uniq: () => req<{ videos: { key: string; name: string; made?: string; original?: string | null; source?: string; variants: { id: string; platform: string; changed: string[]; title?: string; url: string | null; pic?: number; sound?: number; mark?: string }[] }[] }>("/api/uniq"),
  threadsSet: (id: string, body: { status?: string; text?: string }) => post<{ ok: boolean }>(`/api/threads/post/${encodeURIComponent(id)}`, body),
  planAnswer: (id: string, text: string) => post<{ ok: boolean }>(`/api/plan/task/${encodeURIComponent(id)}/answer`, { text }).then(notifyMe),
  planStatus: (id: string, status: string, closed_where = "") => post<{ ok: boolean }>(`/api/plan/task/${encodeURIComponent(id)}`, { status, closed_where }).then(notifyMe),
  planBoard: (id: string, board: string) => post<{ ok: boolean }>(`/api/plan/task/${encodeURIComponent(id)}/board`, { board }),
  planWeek: (kind: string, key: string, value: unknown) => post<{ ok: boolean }>("/api/plan/week", { kind, key, value }),
  planColumns: (columns: PlanColumn[]) => post<{ ok: boolean }>("/api/plan/columns", { columns }),
  planIdea: (text: string) => post<{ ok: boolean; id: string }>("/api/plan/idea", { text }),
  planTask: (id: string, status: string) => post<{ ok: boolean }>(`/api/plan/task/${encodeURIComponent(id)}`, { status }),
  meUnseen: (key: string) => post<{ ok: boolean }>("/api/me/unseen", { key }).then(notifyMe),
  meSeen: (key: string) => post<{ ok: boolean }>("/api/me/seen", { key }).then(notifyMe),
  mePlace: (path: string, video: string) => post<{ ok: boolean }>("/api/me/place", { path, video }),
  jobs: () => req<{ waiting: { id: string; step: string; args: string[] }[]; recent: Ev[]; orders: { id: string; time: string; subject: string; kind: string; items: number; stage: string; note: string; eta: string | null }[]; journal: { id: string; time: string; type: string; subject: string; text: string }[] }>("/api/jobs"),
  inbox: () => req<Inbox>("/api/inbox"),
  fetchUrl: (url: string, style: string, analyze: boolean, approve_spend = false) =>
    post<Queued>("/api/fetch", { url, style: style || null, analyze, approve_spend }),
  footage: (folder: string, project: string) => post<Queued>("/api/footage", { folder, project }),
  media: () => req<Media>("/api/media"),
  desk: () => req<Desk>("/api/desk"),
  ready: () => req<{ id: string; title: string; version: string; status: string; size_mb: number; url: string }[]>("/api/ready"),
  videos: () => req<ProjectVideos[]>("/api/videos"),
  flow: () => req<{ total: number; accepted: number; median_h: number | null; in_norm: number; drafts_avg: number | null }>("/api/flow"),
  insta: () => req<{ reels: InstaReel[] }>("/api/insta"),
  instaPull: () => post<{ reels: number }>("/api/insta/pull", {}),
  publishing: () => req<PublishingData>("/api/publishing"),
  shipped: () => req<{ platforms: Record<string, string>; videos: { id: string; title: string; mark: string; cover: string | null; final: string; changed: string | null; captions: Record<string, string>; music?: string; color?: string; plan_date?: string; posted?: string }[] }>("/api/shipped"),
  shippedPublish: (id: string, date: string, posted: string) => post<{ ok: boolean }>(`/api/shipped/${encodeURIComponent(id)}/publish`, { date, posted }),
  shippedColor: (id: string, color: string) => post<{ ok: boolean }>(`/api/shipped/${encodeURIComponent(id)}/color`, { color }),
  addJob: (step: string, args: string[]) => post<Queued>("/api/jobs", { step, args }),
  addStyleRefs: (style: string, urls: string[], approve_spend = false) =>
    post<{ tasks: string[]; count: number }>(`/api/styles/${encodeURIComponent(style)}/refs`, { urls, approve_spend }),
  createStyle: (name: string, format: string, urls: string[], engine: string, approve_spend = false) =>
    post<{ id: string; count: number }>("/api/styles", { name, format, urls, engine, approve_spend }),
  downloads: (style: string) => req<Download[]>(`/api/styles/${encodeURIComponent(style)}/downloads`),
  clips: () => req<{ sources: ClipSource[] }>("/api/clips"),
  clipDecision: (clip: string, verdict: string, comment: string) => post<{ event: string }>("/api/clips/decision", { clip, verdict, comment }),
  uploadInsert: (source: string, n: number, f: File) =>
    fetch(`/api/clips/${encodeURIComponent(source)}/${n}/insert?name=${encodeURIComponent(f.name)}`, { method: "POST", body: f })
      .then((r) => (r.ok ? r.json() : r.json().then((e) => Promise.reject(new Error(e.detail ?? "ошибка загрузки"))))),
  montage: (src: string, n: number) => req<Montage>(`/api/clips/${encodeURIComponent(src)}/${n}/montage`),
  saveMontage: (src: string, n: number, p: MontageParams) => fetch(`/api/clips/${encodeURIComponent(src)}/${n}/montage`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) }),
  renderClip: (src: string, n: number) => post<{ started: boolean }>(`/api/clips/${encodeURIComponent(src)}/${n}/render`, {}),
  transcript: (src: string, n: number) => req<{ words: { t: string; from: number; orig: string }[]; edited: boolean }>(`/api/clips/${encodeURIComponent(src)}/${n}/transcript`),
  saveTranscript: (src: string, n: number, words: string[]) => fetch(`/api/clips/${encodeURIComponent(src)}/${n}/transcript`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ words }) })
    .then(async (r) => { if (!r.ok) throw new Error((await r.json().catch(() => ({}))).detail ?? `Ошибка ${r.status}`); }),
  clipNotes: (src: string, n: number) => req<{ notes: ClipNote[]; work: Work | null }>(`/api/clips/${encodeURIComponent(src)}/${n}/notes`),
  clipStage: (src: string, n: number, stage: string, done: boolean) => post<{ stages: Clip["stages"] }>(`/api/clips/${encodeURIComponent(src)}/${n}/stage`, { stage, done }),
  clipMark: (src: string, n: number, mark: string) => post<{ mark: string }>(`/api/clips/${encodeURIComponent(src)}/${n}/mark`, { mark }),
  addClipNote: (src: string, n: number, text: string) => post<{ event: string }>(`/api/clips/${encodeURIComponent(src)}/${n}/notes`, { text }),
  addClipNoteAll: (src: string, text: string) => post<{ event: string }>(`/api/clips/${encodeURIComponent(src)}/notes-all`, { text }),
  clipsWork: (source: string) => post<{ work: Work }>(`/api/clips/${encodeURIComponent(source)}/work`, {}),
  youtube: () => req<YtShelf>("/api/youtube"),
  addYoutube: (urls: string[]) => post<{ tasks: string[]; count: number }>("/api/youtube/refs", { urls }),
  youtubePatterns: (text = "") => post<{ work: Ev }>("/api/youtube/patterns", { text }),
  colors: () => req<Record<string, string>>("/api/colors"),
  setColor: (key: string, color: string) => post<{ ok: boolean }>("/api/colors", { key, color }),
  findingAnswer: (id: string, text: string) => post<{ ok: boolean }>(`/api/findings/${encodeURIComponent(id)}/answer`, { text }).then(notifyMe),
  doc: (path: string) => req<{ path: string; text: string }>(`/api/doc?path=${encodeURIComponent(path)}`),
  colorStyle: (style: string, color: string) => post<{ color: string }>(`/api/styles/${encodeURIComponent(style)}/color`, { color }),
  renameStyle: (style: string, name: string) => post<{ name: string }>(`/api/styles/${encodeURIComponent(style)}/name`, { name }),
  video: (id: string) => req<VideoFull>(`/api/videos/${encodeURIComponent(id)}`),
  timeline: (id: string) => req<Timeline>(`/api/videos/${encodeURIComponent(id)}/timeline`),
  stripUrl: (id: string, version: string | null) => `/api/videos/${encodeURIComponent(id)}/strip?v=${encodeURIComponent(version ?? "")}`,
  commentAt: (id: string, text: string, at: number | null, target: Target | null) =>
    post<{ event: string; message?: string }>(`/api/videos/${encodeURIComponent(id)}/comments`, { text, kind: "note", at, target }),
  fonts: () => req<FontPick[]>("/api/fonts"),
  videoHide: (id: string, hidden: boolean) => post<{ event: string; hidden: boolean }>(`/api/videos/${encodeURIComponent(id)}/hide`, { hidden }),
  videoMark: (id: string, mark: VideoMarkId) => post<{ event: string; mark: VideoMarkId }>(`/api/videos/${encodeURIComponent(id)}/mark`, { mark }),
  chooseFont: (id: string, font: string, source: string) => post<{ event: string; message?: string }>(`/api/videos/${encodeURIComponent(id)}/font`, { font, source }),
  answer: (id: string, question: string, text: string, pick?: number) =>
    post<{ event: string; message?: string }>(`/api/videos/${encodeURIComponent(id)}/answers`, { question, text, pick }).then(notifyMe),
  workState: (id: string) => req<WorkState>(`/api/videos/${encodeURIComponent(id)}/work`),
  giveWork: (id: string, note = "") => post<{ event: string; work: Work }>(`/api/videos/${encodeURIComponent(id)}/work`, { note }),
  comment: (id: string, text: string, kind: "note" | "like" | "fix", timecode: string) =>
    post<{ event: string; message?: string }>(`/api/videos/${encodeURIComponent(id)}/comments`, { text, kind, timecode }),
};

export const img = (path: string) => `/base/${path}`;

export type DigestIssue = { date: string; text: string };

export type ThreadsPost = { id: string; topic?: string; status: "draft" | "approved" | "published" | "rejected"; text: string; url?: string; published_at?: string; error?: string };
export type ThreadsData = { goal: string; regime: { start: string; per_day_by_week: number[]; per_day_by_day: [number, number][]; windows_msk: string[]; rules: string[]; source: string };
  topics: { id: string; title: string; why: string; from?: string }[]; posts: ThreadsPost[] };

export type TgPost = { id: string; date: string; title: string; status: "draft" | "approved" | "published" | "rejected"; text: string; sources?: string[]; note?: string };
