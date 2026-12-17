#!/usr/bin/env python3
"""Génère privacy.html, legal.html et delete-account.html à partir des textes de app/*.md.

Les fichiers app/*.md sont la seule source : l'app Sillage les lit aussi (écran « Confidentialité »).
Après avoir modifié un texte : python3 tools/build_legal.py, puis commit.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGS = ["fr", "en", "es"]

PAGES = {
    "privacy.html": {"docs": ["privacy"], "title": {"fr": "Confidentialité", "en": "Privacy", "es": "Privacidad"}},
    "legal.html": {"docs": ["terms", "legal-notice"], "title": {"fr": "Conditions & mentions légales", "en": "Terms & legal notice", "es": "Condiciones y aviso legal"}},
    "delete-account.html": {"docs": ["delete-account"], "title": {"fr": "Supprimer mon compte", "en": "Delete my account", "es": "Eliminar mi cuenta"}},
}


def inline(text):
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\[(.+?)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', out)
    out = re.sub(r"(?<![\w@/.])([\w.+-]+@[\w-]+\.[\w.]+\w)", r'<a href="mailto:\1">\1</a>', out)
    return out


def md_to_html(md):
    parts = []
    for block in re.split(r"\n\s*\n", md.strip().replace("\r", "")):
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        if not lines:
            continue
        first = lines[0]
        if first.startswith("## "):
            parts.append(f"<h2>{inline(first[3:])}</h2>")
            lines = lines[1:]
        elif first.startswith("# "):
            parts.append(f"<h1>{inline(first[2:])}</h1>")
            lines = lines[1:]
        if not lines:
            continue
        if all(re.match(r"^[-*]\s", l) for l in lines):
            items = "".join(f"<li>{inline(re.sub(r'^[-*]\s*', '', l))}</li>" for l in lines)
            parts.append(f"<ul>{items}</ul>")
        elif all(re.match(r"^\d+\.\s", l) for l in lines):
            items = "".join(f"<li>{inline(re.sub(r'^\d+\.\s*', '', l))}</li>" for l in lines)
            parts.append(f"<ol>{items}</ol>")
        else:
            parts.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(parts)


TEMPLATE = """<!doctype html>
<!-- Fichier généré par tools/build_legal.py à partir de app/*.md : ne pas modifier à la main. -->
<html lang="en">

<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Sillage – {title_en}</title>
    <style>
        body {{ margin: 0 auto; max-width: 640px; padding: 32px 20px; background: #000; color: #e6e6e6; font: 16px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif }}
        h1 {{ font-size: 24px }}
        h2 {{ font-size: 18px; margin-top: 32px }}
        a {{ color: #2ecc71 }}
        nav {{ display: flex; justify-content: space-between; gap: 12px }}
        nav span a {{ margin-left: 10px }}
        nav span a.on {{ color: #e6e6e6; text-decoration: none; font-weight: 600 }}
        section + section {{ margin-top: 48px }}
        [hidden] {{ display: none !important }}
    </style>
    <link rel="icon" href="favicon.ico" sizes="48x48">
    <link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
    <link rel="apple-touch-icon" href="apple-touch-icon.png">
</head>

<body>
    <nav><a href="./">← Sillage</a><span><a href="?lang=fr" data-l="fr">FR</a><a href="?lang=en" data-l="en">EN</a><a href="?lang=es" data-l="es">ES</a></span></nav>
{sections}
    <script>
        // Langue : ?lang=xx, sinon celle du navigateur (fr, es), sinon anglais.
        var titles = {titles};
        var q = (location.search.match(/[?&]lang=(fr|en|es)/) || [])[1];
        var nav = (navigator.language || "en").toLowerCase().slice(0, 2);
        var lang = q || (titles[nav] ? nav : "en");
        document.documentElement.lang = lang;
        document.querySelectorAll('div[lang="' + lang + '"]').forEach(function (s) {{ s.hidden = false; }});
        document.querySelectorAll("nav span a").forEach(function (a) {{ if (a.dataset.l === lang) a.className = "on"; }});
        document.title = "Sillage – " + titles[lang];
    </script>
    <noscript>
        <style>
            div[hidden] {{ display: block !important }}
        </style>
    </noscript>
</body>

</html>
"""


def build():
    for page, cfg in PAGES.items():
        blocks = []
        for lang in LANGS:
            docs = "\n".join(
                f"<section>\n{md_to_html((ROOT / 'app' / f'{d}-{lang}.md').read_text(encoding='utf-8'))}\n</section>"
                for d in cfg["docs"]
            )
            blocks.append(f'    <div lang="{lang}" hidden>\n{docs}\n    </div>')
        titles = "{" + ", ".join(f'{l}: "{cfg["title"][l]}"' for l in LANGS) + "}"
        out = TEMPLATE.format(title_en=cfg["title"]["en"], sections="\n".join(blocks), titles=titles)
        (ROOT / page).write_text(out, encoding="utf-8")
        print("écrit", page)


if __name__ == "__main__":
    build()
