"""Prepare the approved speech cuts without baking in graphics."""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from render import ff, file_list, get_words, split


def prepare(slug):
    plan = json.loads((HERE.parent / f"{slug}.json").read_text())
    out = HERE / "cuts" / slug
    out.mkdir(parents=True, exist_ok=True)
    parts = []
    for clip, selection in plan["clips"]:
        fixes = {**plan.get("fix", {}), **plan.get("clip_fixes", {}).get(str(clip), {})}
        words = get_words(clip, fixes, plan.get("word_fixes", {}).get(str(clip), {}))
        for src, start, stop, _ in split(clip, words, selection):
            part = out / f"cut-{len(parts):03d}.mp4"
            if not part.exists():
                partial = part.with_suffix(".partial.mp4")
                duration = stop - start
                fade_out = max(0, duration - 0.018)
                video = (
                    "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,"
                    "crop=1080:1920,setsar=1,format=yuv420p"
                )
                audio = (
                    "aformat=sample_rates=48000:channel_layouts=mono,highpass=f=70,"
                    f"afade=t=in:d=0.035,afade=t=out:st={fade_out:.5f}:d=0.018"
                )
                ff("-filter_threads", 1, "-threads", 1, "-ss", start, "-i", src,
                   "-t", f"{duration:.8f}", "-map", "0:v:0", "-map", "0:a:0",
                   "-vf", video, "-af", audio, "-c:v", "libx264", "-preset", "ultrafast",
                   "-crf", 19, "-threads", 2, "-c:a", "alac", partial)
                os.replace(partial, part)
            parts.append(part)
    file_list(out / "cuts.txt", parts)
    print(slug, len(parts), flush=True)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        prepare(name)
