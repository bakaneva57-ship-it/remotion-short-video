"""Ручные правки текста слайдов из Студии (19.11): src/text-overrides.json = {"03": [{"orig","text","nth"}]}.
apply_page() применяет их к html слайда при сборке (bravesafe.render), чтобы build.py не стирал правки."""
import html, json, re
from pathlib import Path


def pattern(text: str) -> re.Pattern:
    """Текстовый узел целиком между тегами: >текст< (с учётом экранирования)."""
    alts = {html.escape(text, quote=False), text}
    return re.compile(r'(>\s*)(' + '|'.join(re.escape(a) for a in alts) + r')(\s*<)')


def replace_nth(page: str, old: str, new: str, nth: int = 0) -> str | None:
    """Заменить nth-е вхождение узла old на new; None, если узла нет."""
    found = list(pattern(old).finditer(page))
    if not found:
        return None
    m = found[nth] if nth < len(found) else found[0]
    return page[:m.start(2)] + html.escape(new, quote=False) + page[m.end(2):]


def load(folder: Path) -> dict:
    f = folder / 'src' / 'text-overrides.json'
    try:
        return json.loads(f.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def apply_page(folder: Path, index: int, page: str) -> str:
    for e in load(folder).get(f'{index:02d}', []):
        out = replace_nth(page, e['orig'], e['text'], e.get('nth', 0))
        if out is None:
            print(f'правка слайда {index:02d} не нашла «{e["orig"][:40]}» — текст в build.py изменился, правка пропущена')
        else:
            page = out
    return page
