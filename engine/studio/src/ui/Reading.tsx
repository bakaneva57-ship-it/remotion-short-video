// Лента читалки (architecture/reader-v0.1.md): дорожки «подписи / лицо / удары / склейки» по времени ролика и цифры стиля словами.
import type { ReactNode } from "react";
import type { Reading, ReadingNumbers } from "../api";

const ZONE: Record<string, string> = { "верх": "вверху", "середина": "в середине", "низ": "внизу" };
const pc = (v: number | null | undefined) => (v == null ? "—" : `${Math.round(v * 100)} %`);

/** Цифры стиля одной фразой: по ним стиль описывается и черновик сверяется с рефом. */
export function readingSummary(n: ReadingNumbers): string {
  const parts = [
    `подписей ${n.captions_per_10s ?? "—"} за 10 с, по ${n.caption_words_avg ?? "—"} слова, держатся ${n.caption_hold_avg_s ?? "—"} с`,
    n.caption_zone ? `чаще ${ZONE[n.caption_zone] ?? n.caption_zone}` : "",
    `печатаются по словам ${pc(n.typing_share)}`,
    `лицо в кадре ${pc(n.face_share)} времени`,
    n.cuts_on_beat_share != null ? `склейки на ударе звука ${pc(n.cuts_on_beat_share)}` : "",
  ];
  return parts.filter(Boolean).join("; ") + ".";
}

function Lane({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="lane">
      <span className="lane-label small muted">{label}</span>
      <div className="lane-track">{children}</div>
    </div>
  );
}

export function ReadingLanes({ r }: { r: Reading }) {
  const at = (t: number) => `${Math.min(100, (100 * t) / r.duration)}%`;
  const span = (a: number, b: number) => ({ left: at(a), width: `${Math.max(0.4, (100 * (b - a)) / r.duration)}%` });
  return (
    <div className="lanes">
      <Lane label="подписи">
        {r.captions.map((c, i) => (
          <span key={i} className={`seg${c.typing ? " typing" : ""}`} style={span(c.from, c.to)} title={`${c.from}–${c.to} с: «${c.s}»`} />
        ))}
      </Lane>
      <Lane label="лицо">{r.faces.map((f, i) => <span key={i} className="seg face" style={span(f.from, f.to)} title={`${f.from}–${f.to} с`} />)}</Lane>
      <Lane label="удары">{r.beats.map((b, i) => <span key={i} className="tick" style={{ left: at(b) }} />)}</Lane>
      <Lane label="склейки">{r.cuts.map((c, i) => <span key={i} className="tick cut" style={{ left: at(c) }} />)}</Lane>
      <p className="small muted lane-note">0–{Math.round(r.duration)} с. Наведите на полоску подписи — увидите текст. {readingSummary(r.numbers)}</p>
    </div>
  );
}
