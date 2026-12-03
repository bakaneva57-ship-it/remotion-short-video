import "./reply-status.css";

export type ReplyState = { state?: string; owner?: string | null; status?: string; who?: string | null };

export function WaitingMark({ count, text = "Ждёт ответа" }: { count?: number; text?: string }) {
  return <span className="reply-badge reply-wait">{text}{count != null && `: ${count}`}</span>;
}

export function ReplyStatus({ waiting, reply }: { waiting: boolean; reply?: ReplyState | null }) {
  if (waiting) return <WaitingMark />;
  const state = reply?.state ?? reply?.status;
  const who = reply?.owner ?? reply?.who;
  const text = state === "done" || state === "applied" ? "Сделано"
    : state === "failed" ? "Принято, нужна доработка"
    : state === "rejected" ? "Ответ рассмотрен"
    : who && state !== "waiting" ? `Принято, в работе у ${who}`
    : "Ответ принят";
  return <span className="reply-badge reply-accepted">{text}</span>;
}
