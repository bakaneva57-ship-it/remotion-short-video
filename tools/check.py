"""Проверка дома content-factory: структура, паспорта, партитуры, ссылки, жёсткие пути.

Запуск из любой папки:  python3 ~/content-factory/tools/check.py [--quiet]
Код выхода 0 = всё в порядке, 1 = есть нарушения (список печатается).

Что проверяется (правила: knowledge/README.md, раздел «Зависимости»):
  1. Обязательные файлы дома (CLAUDE.md, knowledge/README.md, ROADMAP, CHANGELOG, шаблоны).
  2. У каждого проекта в projects/ есть README.md и CHANGELOG.md.
  3. У каждого ролика projects/<проект>/videos/<ролик>/ есть PASSPORT.md и SCORE.md.
  4. Относительные ссылки в .md ведут на существующие файлы (кроме knowledge/research и knowledge/history).
  5. В коде движка нет жёстких путей пользователя: все пути берутся из engine/remotion/scripts/paths.py|paths.sh.
"""
import re
import sys
from pathlib import Path

FACTORY = Path(__file__).resolve().parent.parent
REQUIRED = [
    "CLAUDE.md",
    "README.md",
    "knowledge/README.md",
    "knowledge/ROADMAP.md",
    "knowledge/CHANGELOG.md",
    "knowledge/pitfalls.md",
    "knowledge/templates/PROJECT.md",
    "knowledge/templates/PASSPORT.md",
    "knowledge/templates/SCORE.md",
    "projects/README.md",
    "engine/remotion/scripts/paths.py",
]
SKIP_LINK_DIRS = {"research", "history", "node_modules", ".venv", "whisper.cpp", "public", "inbox", "work", "cd-sources", "карусели-отклонены-24-11"}  # cd-sources: чужие репо для креативного директора (17.11), не наши ссылки
LINK = re.compile(r"\]\(([^)#\s]+)(?:#[^)]*)?\)")
HARDCODED = re.compile(r"/Users/darabakaneva|remotion-short-video|Movies/Ролики|Mobile Documents|Desktop/(?:монтаж|Сайты)")
CODE_DIRS = ["engine/factory", "engine/remotion/scripts", "engine/remotion/src", "engine/blender", "engine/hyperframes", "tools"]
CODE_EXT = {".py", ".sh", ".ts", ".tsx", ".mjs", ".js"}
CODE_ALLOW = {"paths.py", "paths.sh", "check.py"}


def is_comment(line: str) -> bool:
    s = line.strip()
    return s.startswith(("#", "//", "*", '"""')) or "#" in s.split('"')[0]


def main() -> int:
    problems: list[str] = []

    for rel in REQUIRED:
        if not (FACTORY / rel).exists():
            problems.append(f"нет обязательного файла: {rel}")

    for proj in sorted(p for p in (FACTORY / "projects").iterdir() if p.is_dir()):
        for need in ("README.md", "CHANGELOG.md"):
            if not (proj / need).exists():
                problems.append(f"проект {proj.name}: нет {need}")
        videos = proj / "videos"
        if videos.is_dir():
            for v in sorted(x for x in videos.iterdir() if x.is_dir()):
                for need in ("PASSPORT.md", "SCORE.md"):
                    if not (v / need).exists():
                        problems.append(f"ролик {proj.name}/{v.name}: нет {need}")

    for md in FACTORY.rglob("*.md"):
        rel_parts = md.relative_to(FACTORY).parts
        if SKIP_LINK_DIRS & set(rel_parts) or rel_parts[0].startswith("."):
            continue
        for target in LINK.findall(md.read_text(errors="ignore")):
            if re.match(r"^[a-z]+:", target) or target.startswith(("/", "~")):
                continue
            if not (md.parent / target).exists():
                problems.append(f"битая ссылка: {md.relative_to(FACTORY)} → {target}")

    for d in CODE_DIRS:
        base = FACTORY / d
        if not base.exists():
            continue
        for f in base.rglob("*"):
            if f.suffix not in CODE_EXT or f.name in CODE_ALLOW or SKIP_LINK_DIRS & set(f.parts):
                continue
            in_doc = False
            for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
                quotes = line.count('"""') + line.count("'''")
                skip = in_doc or quotes > 0
                if quotes % 2:
                    in_doc = not in_doc
                if HARDCODED.search(line) and not skip and not is_comment(line):
                    problems.append(f"жёсткий путь в коде: {f.relative_to(FACTORY)}:{n} (бери из scripts/paths.py)")

    try:  # предупреждения целостности Студии (не нарушения): рендер без записи, заказ без движения, правка без заказа
        import subprocess
        py = FACTORY / "engine" / "remotion" / ".venv" / "bin" / "python"
        w = subprocess.run([str(py), "-c", "from factory import autopilot as A; print('\\n'.join(A.integrity()))"],
                           env={"PYTHONPATH": str(FACTORY / "engine"), "PATH": "/usr/bin:/bin"}, capture_output=True, text=True, timeout=60)
        warns = [x for x in w.stdout.splitlines() if x]
        if warns and "--quiet" not in sys.argv:
            print(f"Целостность Студии: {len(warns)} предупреждений (не нарушения)")
            for x in warns[:15]:
                print(" ~", x)
    except Exception:
        pass

    if problems:
        print(f"Проверка дома: {len(problems)} нарушений")
        for p in problems:
            print(" -", p)
        return 1
    if "--quiet" not in sys.argv:
        print("Проверка дома: всё в порядке")
    return 0


if __name__ == "__main__":
    sys.exit(main())
