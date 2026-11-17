// Загрузка исходников в проект (studio-work-v0.1, шаг 6): перетащить файлы → полоска загрузки у каждого → «Разобрать» →
// шаги по клипам (расшифровка, разбор) и «готово примерно к»; Claude получает заказ предложить ролики из этих клипов.
import { useEffect, useState, type DragEvent } from "react";
import { useSearchParams } from "react-router-dom";
import { api, type UploadBatch } from "../api";
import { Help } from "./marks";
import { hm } from "./format";
import { useLoad } from "./useLoad";

const mb = (n: number) => `${(n / 1048576).toFixed(n > 1048576 * 10 ? 0 : 1)} МБ`;
const sec = (s: number) => (s >= 60 ? `${Math.floor(s / 60)} мин ${Math.round(s % 60)} с` : `${Math.round(s)} с`);
const BUSY = new Set(["в очереди", "идёт"]);

export function Uploader() {
  const [params] = useSearchParams();
  const recipe = params.get("recipe") ?? "";
  const context = useLoad(() => recipe ? api.recipeContext(recipe) : Promise.resolve(null), [recipe]);
  const projects = useLoad(api.projects);
  const [project, setProjectState] = useState(() => { try { return localStorage.getItem("upload.project") ?? ""; } catch { return ""; } });
  const setProject = (p: string) => { setProjectState(p); try { localStorage.setItem("upload.project", p); } catch { /* без памяти браузера */ } };
  const [sending, setSending] = useState<{ name: string; share: number; error?: string }[]>([]);
  const [batches, setBatches] = useState<UploadBatch[]>([]);
  const [over, setOver] = useState(false);
  const [msg, setMsg] = useState("");
  // по умолчанию — последний выбранный, иначе проект, где больше всего роликов (её разговорные)
  const pid = project || [...(projects.data ?? [])].sort((a, b) => b.videos - a.videos)[0]?.id || "";

  const load = () => { if (pid) api.uploads(pid).then((r) => setBatches(r.batches), () => {}); };
  useEffect(load, [pid]);
  const busy = batches.some((b) => b.footage === "в очереди" || b.footage === "идёт" || b.files.some((f) => BUSY.has(f.state)));
  useEffect(() => {
    if (!busy) return;
    const t = setInterval(load, 10000);
    return () => clearInterval(t);
  }, [busy, pid]);

  const send = async (files: FileList | File[]) => {
    const list = Array.from(files);
    setSending(list.map((f) => ({ name: f.name, share: 0 })));
    for (const [i, f] of list.entries()) {  // по одному: восемь гигабайт памяти и один диск
      try {
        await api.uploadFile(pid, f, (share) => setSending((s) => s.map((x, k) => (k === i ? { ...x, share } : x))), recipe);
        setSending((s) => s.map((x, k) => (k === i ? { ...x, share: 1 } : x)));
      } catch (e) {
        setSending((s) => s.map((x, k) => (k === i ? { ...x, error: (e as Error).message } : x)));
      }
    }
    load();
  };
  const drop = (e: DragEvent) => { e.preventDefault(); setOver(false); if (e.dataTransfer.files.length) send(e.dataTransfer.files); };
  const process = (b: string) => api.processBatch(pid, b).then((r) => { setMsg(`Поставлено задач: ${r.tasks}. Claude получил заказ предложить ролики.`); load(); },
    (e: Error) => setMsg(e.message));

  return (
    <div className="uploader">
      {recipe && <div className="panel" style={{ marginBottom: 12 }}>
        <strong>Снято по рецепту дня</strong>
        {context.error ? <p role="alert">{context.error}. Вернись в Instagram и выбери тему ещё раз.</p>
          : context.data ? <><p>{context.data.topic}</p><a href={context.data.reference} target="_blank" rel="noreferrer">Реф {context.data.author}</a>
            <p className="muted small">Добавь исходник и нажми «Разобрать» в загруженной партии. Тема и реф передадутся вместе с ним.</p></>
          : <p>Открываю выбранную тему…</p>}
      </div>}
      <div className="row">
        <label className="field"><span>Проект</span>
          <select value={pid} onChange={(e) => setProject(e.target.value)}>
            {(projects.data ?? []).map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
          </select>
        </label>
        <Help k="inbox.upload" />
      </div>
      <label className={`dropzone ${over ? "over" : ""}`} onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)} onDrop={drop}>
        <input type="file" multiple accept="video/*,image/*,audio/*" onChange={(e) => e.target.files && send(e.target.files)} />
        <span>Перетащите сюда клипы с телефона или нажмите, чтобы выбрать. Оригиналы лягут в папку проекта.</span>
      </label>
      {sending.length > 0 && (
        <ul className="up-list small">
          {sending.map((s) => (
            <li key={s.name}><span>{s.name}</span>
              {s.error ? <span className="status-fail">{s.error}</span>
                : <span className="up-bar" aria-label={`загружено ${Math.round(s.share * 100)} %`}><i style={{ width: `${s.share * 100}%` }} /></span>}
            </li>
          ))}
        </ul>
      )}
      {msg && <p className="small">{msg}</p>}
      {batches.length > 0 && <details className="small"><summary className="muted">Что уже загружено ({batches.length})</summary>
      {batches.map((b) => {
        const fresh = b.files.some((f) => f.state === "не начат") && b.files.length > 0;
        return (
          <div key={b.batch} className="batch">
            <div className="title-row small">
              <strong>{b.batch}</strong><span className="muted">файлов {b.files.length}, разбор: {b.footage}</span>
              {b.eta && <span>готово примерно к {hm(b.eta)}, через {Math.max(1, Math.round(b.left_min))} мин</span>}
              {fresh && <button className="small-btn" onClick={() => process(b.batch)}>Разобрать</button>}
            </div>
            {b.files.length > 0 && (
              <table className="batch-files small">
                <tbody>
                  {b.files.map((f) => (
                    <tr key={f.name}>
                      <td>{f.name}</td><td className="muted">{f.seconds ? sec(f.seconds) : mb(f.size)}</td>
                      <td className={f.state === "готово" ? "status-ok" : f.state === "ошибка" ? "status-fail" : BUSY.has(f.state) ? "" : "muted"}>{f.state}</td>
                      <td className="muted">{f.text ? `«${f.text}…»` : ""}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        );
      })}
      </details>}
    </div>
  );
}
