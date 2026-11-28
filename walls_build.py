"""Walls o'yini hujjatlari: content/walls/<til>/*.md -> walls/... (build.py dagi render() bilan).

Manba StudentClubs repo'sidagi walls/store/legal/*.md; o'zgarsa shu yerga nusxalab `python3 walls_build.py`.
Manzillar: /walls/privacy, /walls/terms (EN), /walls/<til>/privacy.html.
"""
import html
import re
from pathlib import Path

from build import render

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "content" / "walls"
OUT = ROOT / "walls"
LANGS = ["en", "ru", "uz"]
DOCS = ["privacy", "terms"]
EMAIL_ADDR = "quvonchbekgafurov07@gmail.com"
UI = {
    "en": {"html_lang": "en", "nav": {"privacy": "Privacy Policy", "terms": "Terms of Use"}, "print": "Print"},
    "ru": {"html_lang": "ru", "nav": {"privacy": "Политика конфиденциальности", "terms": "Условия использования"}, "print": "Печать"},
    "uz": {"html_lang": "uz", "nav": {"privacy": "Maxfiylik siyosati", "terms": "Foydalanish shartlari"}, "print": "Chop etish"},
}
URL = re.compile(r"(https://[^\s<]+[^\s<.,;)])")


def normalize(md: str) -> str:
    """Davom satrlarini oldingisiga qo'shadi, `1.` ro'yxatini `-` ga, `_…_` satrini izohga aylantiradi."""
    lines = []
    for raw in md.splitlines():
        if raw.startswith("  ") and raw.strip() and lines and lines[-1].strip():
            lines[-1] = lines[-1].rstrip() + " " + raw.strip()
            continue
        line = re.sub(r"^\d+\.\s+", "- ", raw)
        if line.startswith("_") and line.rstrip().endswith("_"):
            line = "> " + line.strip("_ ")
        lines.append(line)
    return "\n".join(lines)


def page(lang, doc, title, body, prefix):
    ui = UI[lang]
    nav = "".join(
        f'<a href="{d}.html"{" aria-current=page" if d == doc else ""}>{ui["nav"][d]}</a>' for d in DOCS
    )
    langs = "".join(
        f'<a href="{prefix}{l}/{doc}.html" lang="{l}"{" aria-current=true" if l == lang else ""}>{l.upper()}</a>'
        for l in LANGS
    )
    return f"""<!doctype html>
<html lang="{ui['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="theme-color" content="#14532d">
<link rel="icon" href="{prefix}../assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}../assets/style.css">
</head>
<body>
<header class="top">
  <div class="wrap bar">
    <a class="brand" href="{doc}.html"><span class="dot"></span>Blockmaze Meme</a>
    <nav class="langs" aria-label="Language">{langs}</nav>
  </div>
  <div class="wrap"><nav class="tabs" aria-label="Documents">{nav}</nav></div>
</header>
<main class="wrap">
<article class="doc"><div class="doc-head"><h1>{html.escape(title)}</h1>
<button class="print" type="button" onclick="window.print()">{ui['print']}</button></div>
{body}
</article>
</main>
<footer class="wrap foot">
  <p>Blockmaze Meme · <a href="mailto:{EMAIL_ADDR}">{EMAIL_ADDR}</a></p>
  <p>© 2026 Blockmaze Meme</p>
</footer>
</body>
</html>
"""


def build():
    written = []
    for lang in LANGS:
        (OUT / lang).mkdir(parents=True, exist_ok=True)
        for doc in DOCS:
            title, body, _ = render(normalize((SRC / lang / f"{doc}.md").read_text(encoding="utf-8")))
            body = URL.sub(r'<a href="\1">\1</a>', body)
            (OUT / lang / f"{doc}.html").write_text(page(lang, doc, title, body, "../"), encoding="utf-8")
            written.append(f"walls/{lang}/{doc}.html")
            if lang == "en":
                (OUT / f"{doc}.html").write_text(page(lang, doc, title, body, ""), encoding="utf-8")
                written.append(f"walls/{doc}.html")
    (OUT / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url=privacy.html">'
        '<title>Blockmaze Meme</title><a href="privacy.html">Blockmaze Meme — Privacy Policy</a>\n',
        encoding="utf-8",
    )
    written.append("walls/index.html")
    return written


if __name__ == "__main__":
    for f in build():
        print("walls:", f)
