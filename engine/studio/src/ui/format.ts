// Общие подписи и форматы Студии: время «чч:мм», длительность «м:сс», движения камеры по-русски.
export const hm = (iso: string) => new Date(iso).toLocaleTimeString("ru-RU", { hour: "2-digit", minute: "2-digit" });

// 299,6 с → «5:00», а не «4:60»: сначала округляем, потом делим
export function mmss(s: number | null | undefined): string {
  if (s == null) return "";
  const r = Math.round(s);
  return `${Math.floor(r / 60)}:${String(r % 60).padStart(2, "0")}`;
}

export const CAMERA: Record<string, string> = {
  static: "статично", short: "короткий план", zoom_in: "наезд", zoom_out: "отъезд", pan_up: "панорама вверх",
  pan_down: "панорама вниз", pan_left: "панорама влево", pan_right: "панорама вправо", unknown: "не определено",
};
