#!/usr/bin/env python3
"""
draft_to_carousel_html.py — Convierte un draft JSON en HTML para que html_carousel_to_pngs lo capture.

Uso:
  python3 draft_to_carousel_html.py <draft.json> <output.html>

Genera un HTML con divs .slide que matchean el selector que usa publish_to_metricool.html_carousel_to_pngs.
Cada slide produce 1 PNG 1080x1350.
"""

import json
import sys
import os
import base64
import html as html_lib


# Logo (light mode, blanco sobre fondos oscuros)
# Busca el logo en TEMPLATES/ de la carpeta del pipeline (el bootstrap copia ahí assets/Logo-light.png).
# El script vive en OUTPUTS/_internal/scripts/, así que la carpeta del pipeline está tres niveles arriba.
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.environ.get("LINKEDIN_PIPELINE_FOLDER") or os.path.normpath(os.path.join(_HERE, "..", "..", ".."))
LOGO_PATH_CANDIDATES = [
    os.path.join(_ROOT, "TEMPLATES", "Logo-light.png"),
    os.path.join(_ROOT, "TEMPLATES", "logo.png"),
    os.path.normpath(os.path.join(_HERE, "..", "assets", "Logo-light.png")),  # ejecutado desde el repo
]


def load_brand():
    """Firma del carrusel desde TEMPLATES/brand.json: {"brand": "Mi Empresa", "handle": "@mi-usuario"}.
    El bootstrap lo crea con los datos del usuario. Sin el fichero, el carrusel sale sin firma."""
    path = os.path.join(_ROOT, "TEMPLATES", "brand.json")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    return {"brand": data.get("brand", ""), "handle": data.get("handle", "")}


BRAND = load_brand()


def load_logo_b64():
    """Encuentra el PNG y lo devuelve como data URI."""
    for p in LOGO_PATH_CANDIDATES:
        if os.path.isfile(p):
            with open(p, 'rb') as f:
                return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
    return None  # fallback: usar wordmark de texto


def esc(s):
    return html_lib.escape(str(s) if s is not None else "")


def slide_html(slide, idx, total, logo_uri):
    n_big = f"{idx+1:02d}"
    typ = slide.get("type", "body")
    title = slide.get("title", "")
    sub = slide.get("sub", "")
    text = slide.get("text", "")

    # Footer con logo PNG si está disponible, fallback a wordmark de texto
    firma = " · ".join(x for x in (BRAND["handle"], BRAND["brand"]) if x)
    if logo_uri:
        foot = f'<div class="s-foot"><img class="logo-img" src="{logo_uri}" alt="{esc(BRAND["brand"]) or "logo"}"><span class="handle">{esc(firma)}</span></div>'
    else:
        foot = f'<div class="s-foot"><span class="wm">{esc(BRAND["brand"])}</span><span class="handle">{esc(BRAND["handle"])}</span></div>'

    if typ == "cover":
        return f'''<div class="slide cover">
  <div class="s-num">{n_big}</div>
  <div class="brand-top"><span class="dot"></span>{esc(BRAND["brand"])}</div>
  <div class="s-body-wrap">
    <h1 class="s-title">{esc(title)}</h1>
    {f'<div class="s-sub">{esc(sub)}</div>' if sub else ''}
  </div>
  {foot}
</div>'''
    if typ == "cta":
        return f'''<div class="slide cta">
  <div class="s-num">{n_big}</div>
  <div class="brand-top"><span class="dot"></span>Tu turno</div>
  <div class="s-body-wrap">
    <h1 class="s-title">{esc(title)}</h1>
    <div class="s-text">{esc(text)}</div>
  </div>
  {foot}
</div>'''
    return f'''<div class="slide">
  <div class="s-num">{n_big}</div>
  <div class="brand-top"><span class="dot"></span>{esc(title)}</div>
  <div class="s-body-wrap">
    <div class="s-text">{esc(text)}</div>
  </div>
  {foot}
</div>'''


CSS = """
:root { --navy: #032149; --navy-2: #0a2e5c; --mint: #3ECDA5; --teal: #0FAEC1; --blue: #45B6F7; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f6f8fb; padding: 40px; }
.carousel { display: flex; gap: 20px; flex-wrap: wrap; }
.slide { flex: 0 0 540px; width: 540px; height: 675px; background: linear-gradient(155deg, #041a3a, var(--navy)); color: #fff; padding: 48px 40px; position: relative; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; border-radius: 22px; box-shadow: 0 16px 48px rgba(3,33,73,.30); }
.slide::after { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px; background: linear-gradient(180deg, var(--mint), var(--teal), var(--blue)); }
.slide .brand-top { display: inline-flex; align-items: center; gap: 8px; font-size: 11px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--mint); padding: 5px 12px; border: 1px solid rgba(62,205,165,.35); border-radius: 99px; background: rgba(62,205,165,.08); align-self: flex-start; }
.slide .brand-top .dot { width: 7px; height: 7px; background: var(--mint); border-radius: 50%; }
.slide .s-title { font-size: 38px; font-weight: 800; letter-spacing: -0.025em; line-height: 1.12; margin: 0; }
.slide .s-sub { font-size: 20px; color: rgba(255,255,255,.78); margin-top: 14px; line-height: 1.35; }
.slide .s-text { font-size: 22px; line-height: 1.42; color: rgba(255,255,255,.94); white-space: pre-line; }
.slide .s-body-wrap { display: flex; flex-direction: column; gap: 16px; flex: 1; justify-content: center; }
.slide .s-foot { display: flex; align-items: center; justify-content: space-between; font-size: 12px; color: rgba(255,255,255,.55); padding-top: 16px; border-top: 1px solid rgba(255,255,255,.08); }
.slide .s-foot .logo-img { height: 22px; width: auto; opacity: 0.95; }
.slide .s-foot .wm { font-weight: 800; font-size: 16px; color: #fff; letter-spacing: -.02em; }
.slide .s-foot .wm .m { color: var(--mint); }
.slide .s-num { position: absolute; top: 28px; right: 32px; font-size: 50px; font-weight: 800; color: transparent; -webkit-text-stroke: 1.5px rgba(62,205,165,.42); }
.slide.cover .s-title { font-size: 46px; line-height: 1.05; }
.slide.cta .s-title { color: var(--mint); font-size: 36px; }
.slide.cta .s-text { font-size: 22px; padding: 18px 20px; border-left: 4px solid var(--mint); background: rgba(62,205,165,.08); border-radius: 0 12px 12px 0; }
"""


def main():
    if len(sys.argv) < 3:
        print("Uso: python3 draft_to_carousel_html.py <draft.json> <output.html>", file=sys.stderr)
        sys.exit(1)

    draft_path = sys.argv[1]
    output_path = sys.argv[2]

    with open(draft_path, encoding='utf-8') as f:
        draft = json.load(f)

    logo_uri = load_logo_b64()
    if logo_uri:
        print(f"  📷 Logo PNG cargado ({len(logo_uri)} chars)", file=sys.stderr)
    else:
        print("  ⚠️  Logo PNG no encontrado, usando wordmark texto", file=sys.stderr)

    slides = draft.get("slides", [])
    title = draft.get("title", "")
    slides_html = "\n".join(slide_html(s, i, len(slides), logo_uri) for i, s in enumerate(slides))

    html = f'''<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>{esc(title)}</title>
<style>{CSS}</style>
</head>
<body>
<div class="carousel">
{slides_html}
</div>
</body>
</html>
'''

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"OK: {len(slides)} slides -> {output_path}")


if __name__ == '__main__':
    main()
