"""Уникализация готового смонтированного рилса (тест t-uniq-test): переставить сильный кусок речи в начало + свой заголовок первых 3,5 с.

Запуск: engine/remotion/.venv/bin/python tools/uniq_recut.py <видео.mp4> <план.json>
План: {"variants": {"a": {"hook": [нач, кон], "title": "текст"}}}. Выход — рядом: <имя>-<вариант>.mp4.
Без зеркала/скорости/шума (research/2026-11-13-уникализация.md): меняем хук, порядок, заголовок и тон голоса +5 % (замер 17.11).
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = Path(__file__).resolve().parents[1] / "library/fonts/шрифты/Evolventa-Bold 2.otf"


def plate(text: str, w: int, out: Path) -> None:
    f = ImageFont.truetype(str(FONT), 46)
    words, lines, cur = text.split(), [], ""
    for x in words:
        t = (cur + " " + x).strip()
        if f.getlength(t) > w - 120 and cur: lines.append(cur); cur = x
        else: cur = t
    lines.append(cur)
    lh = 58; h = lh * len(lines) + 40
    im = Image.new("RGBA", (w, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y0 = 70
    d.rounded_rectangle([40, y0, w - 40, y0 + h], 22, fill=(245, 242, 235, 255))
    for i, l in enumerate(lines):
        d.text((w / 2, y0 + 20 + i * lh + lh / 2), l, font=f, fill=(15, 15, 15), anchor="mm")
    im.save(out)


def main() -> None:
    src, plan = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text())
    W, H = map(int, subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", src]).decode().strip().split(","))
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src]))
    for k, v in plan["variants"].items():
        a, b = v["hook"]
        segs = [(a, b), (0, a), (b, dur)]
        png = src.with_name(f"{src.stem}-{k}-title.png"); plate(v["title"], 720, png)
        # стык плавный (её правка 17.11: «заминка… не плавная склейка»): картинка и звук перетекают XF секунд
        XF = 0.3
        segs = [(s, e) for s, e in segs if e - s > XF * 2]
        fc = "".join(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS[a{i}];" for i, (s, e) in enumerate(segs))
        lv, la, t = "v0", "a0", segs[0][1] - segs[0][0]
        for i in range(1, len(segs)):
            fc += f"[{lv}][v{i}]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[xv{i}];[{la}][a{i}]acrossfade=d={XF}[xa{i}];"
            lv, la, t = f"xv{i}", f"xa{i}", t + (segs[i][1] - segs[i][0]) - XF
        # звук (замер 17.11, research/2026-11-17-уникализация-замер.md): тон голоса +5 % при той же скорости ломает отпечаток Chromaprint
        # (0 % совпадений; +3 % и тон вниз −5 % — нет). В плане "pitch": 1.0 выключает.
        k_p = v.get("pitch", 1.05)
        if k_p != 1.0:
            fc += f"[{la}]aresample=48000,asetrate=48000*{k_p},aresample=48000,atempo={1 / k_p:.5f}[ap];"; la = "ap"
        # картинка (её «приближение окей» 17.11): кадр крупнее на 6 % от центра — PDQ перестаёт узнавать (замер: ≥5 % → 6 % совпадений)
        z = v.get("zoom", 1.06)
        if z != 1.0:
            fc += f"[{lv}]scale=trunc(iw*{z}/2)*2:-2,crop={W}:{H}[zv];"; lv = "zv"
        fc += f"[{lv}][1:v]overlay=0:0:enable='lt(t,3.5)'[ov]"
        out = src.with_name(f"{src.stem}-{k}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-i", png, "-filter_complex", fc, "-map", "[ov]", "-map", f"[{la}]",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        print(out)


if __name__ == "__main__":
    main()
