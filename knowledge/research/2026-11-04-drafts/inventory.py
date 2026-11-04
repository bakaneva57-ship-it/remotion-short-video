"""Опись скриптов дома для аудита: описание, строки, синтаксис, дата последней правки в git, кто ссылается."""
import ast, json, re, subprocess, sys
from pathlib import Path
F = Path.home() / "content-factory"
dirs = ["engine/remotion/scripts", "engine/remotion/scripts/tools", "engine/remotion/scripts/plans", "tools",
        "engine/blender/dialog", "engine/blender/lift", "engine/blender/vibe"]
files = []
for d in dirs:
    p = F / d
    if p.is_dir():
        files += [f for f in sorted(p.iterdir()) if f.suffix in {".py", ".sh", ".mjs", ".js", ".ts"} and f.is_file()]
# корпус для ссылок: документы + код
corpus = []
for g in ["knowledge/**/*.md", "projects/**/*.md", "engine/**/*.md", "CLAUDE.md", "engine/remotion/scripts/**/*", "tools/*",
          "engine/remotion/package.json", "engine/blender/**/*.py", "engine/blender/**/*.sh", ".claude/**/*"]:
    for f in F.glob(g):
        if f.is_file() and f.stat().st_size < 2_000_000 and "node_modules" not in str(f) and "__pycache__" not in str(f):
            try: corpus.append((f, f.read_text(errors="ignore")))
            except Exception: pass
out = []
for f in files:
    t = f.read_text(errors="ignore")
    lines = t.count("\n")
    if f.suffix == ".py":
        try:
            m = ast.parse(t); doc = (ast.get_docstring(m) or "").split("\n")[0]; ok = "ok"
        except SyntaxError as e:
            doc, ok = "", f"СИНТАКСИС: {e.msg}"
        if not doc:
            first = [l for l in t.splitlines() if l.startswith("#") and not l.startswith("#!")]
            doc = first[0].lstrip("# ") if first else ""
    else:
        first = [l for l in t.splitlines()[:5] if l.startswith(("#", "//")) and not l.startswith("#!")]
        doc = first[0].lstrip("#/ ") if first else ""
        if f.suffix == ".sh":
            r = subprocess.run(["bash", "-n", str(f)], capture_output=True, text=True); ok = "ok" if r.returncode == 0 else "СИНТАКСИС"
        else:
            r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True); ok = "ok" if r.returncode == 0 else "СИНТАКСИС"
    git = subprocess.run(["git", "-C", str(F), "log", "-1", "--format=%cs", "--follow", "--", str(f.relative_to(F))],
                         capture_output=True, text=True).stdout.strip()
    name = f.name
    refs = sorted({str(c.relative_to(F)) for c, txt in corpus if c != f and name in txt})
    hard = bool(re.search(r"/Users/|~/Desktop|Desktop/монтаж", t)) and name not in {"paths.py", "paths.sh"}
    out.append({"file": str(f.relative_to(F)), "doc": doc[:140], "lines": lines, "syntax": ok, "git": git,
                "refs": len(refs), "ref_docs": [r for r in refs if r.endswith(".md")][:6],
                "ref_code": [r for r in refs if not r.endswith(".md")][:6], "hardpath": hard})
json.dump(out, sys.stdout, ensure_ascii=False, indent=1)
