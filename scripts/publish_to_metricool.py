#!/usr/bin/env python3
"""
publish_to_metricool.py — Módulo de bajo nivel para publicar carruseles LinkedIn vía Metricool API.

Función única: convertir un draft (post text + 9 slides HTML) en un post programado en Metricool.

Las 5 funciones públicas que el orquestador (publish_due_drafts.py) importa:
  - load_env()                 → lee SCRIPTS/metricool/.env
  - html_carousel_to_pngs()    → captura PNGs de cada .slide del HTML vía Playwright
  - pngs_to_carousel_pdf()     → combina PNGs en un PDF (con Pillow)
  - encode_pdf_base64()        → b64 encoding del PDF para enviar a la API
  - schedule_post()            → POST a Metricool /api/v1/scheduler/posts

═════════════════════════════════════════════════════════════════════════════
CÓMO ENCONTRAR LAS CREDENCIALES METRICOOL
═════════════════════════════════════════════════════════════════════════════

Necesitas plan Advanced o Custom (~25-50 EUR/mes).

1. METRICOOL_TOKEN
   - Ve a: https://app.metricool.com → Settings (icono engranaje) → "API"
   - Botón "Generate token" → copia el string largo (alfanumérico)
   - El token NO caduca pero puedes regenerarlo si lo expones

2. METRICOOL_USER_ID
   - Login en app.metricool.com
   - Mira la URL del dashboard: app.metricool.com/?id=XXXXXXX&blogId=YYYYYYY
   - El XXXXXXX (parámetro `id`) es tu METRICOOL_USER_ID

3. METRICOOL_BLOG_ID
   - Misma URL: el YYYYYYY (parámetro `blogId`) es tu METRICOOL_BLOG_ID
   - Si gestionas varias marcas, elige el blog correspondiente al perfil de LinkedIn
     que vas a programar y copia ese blogId.

Alternativa: ejecuta este script con `--list-profiles` para listar todos los blogs
asociados a tu token (requiere TOKEN y USER_ID ya configurados).

═════════════════════════════════════════════════════════════════════════════
DEPENDENCIAS
═════════════════════════════════════════════════════════════════════════════

  pip install playwright pillow requests
  python -m playwright install chromium

═════════════════════════════════════════════════════════════════════════════
USO STANDALONE (debug)
═════════════════════════════════════════════════════════════════════════════

  python3 publish_to_metricool.py --list-profiles
  python3 publish_to_metricool.py --test-credentials
  python3 publish_to_metricool.py --capture-only path/to/carousel.html
"""

import argparse
import base64
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────────────────────────────────
# Constantes Metricool
# ─────────────────────────────────────────────────────────────────────────

METRICOOL_API_BASE = "https://app.metricool.com/api/v1"
METRICOOL_SCHEDULER_PATH = "/scheduler/posts"
METRICOOL_PROFILES_PATH = "/admin/simpleProfiles"

DEFAULT_SLIDE_WIDTH = 1080
DEFAULT_SLIDE_HEIGHT = 1080
DEFAULT_TIMEZONE = "Europe/Madrid"


# ─────────────────────────────────────────────────────────────────────────
# load_env()
# ─────────────────────────────────────────────────────────────────────────

def load_env(env_path=None):
    """Lee el .env y devuelve un dict con las variables.

    Si env_path es None, busca SCRIPTS/metricool/.env subiendo desde el script.
    """
    if env_path is None:
        # Busca relativamente: este archivo está en SCRIPTS/metricool/ o en OUTPUTS/_internal/scripts/
        here = Path(__file__).resolve().parent
        candidates = [
            here / ".env",                                     # mismo dir
            here.parent.parent / "SCRIPTS" / "metricool" / ".env",  # desde OUTPUTS/_internal/scripts/
            here.parent / "metricool" / ".env",                # desde SCRIPTS/
        ]
        for c in candidates:
            if c.exists():
                env_path = c
                break
        if env_path is None:
            raise FileNotFoundError(
                "No encuentro .env. Buscado en: " + ", ".join(str(c) for c in candidates)
            )

    config = {}
    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            config[k.strip()] = v.strip().strip('"').strip("'")

    # Validación mínima — solo las 3 obligatorias
    required = ["METRICOOL_TOKEN", "METRICOOL_USER_ID", "METRICOOL_BLOG_ID"]
    missing = [k for k in required if not config.get(k)]
    if missing:
        raise RuntimeError(
            f"Faltan vars en .env: {missing}. Ver instrucciones en publish_to_metricool.py header."
        )

    # Defaults
    config.setdefault("METRICOOL_TIMEZONE", DEFAULT_TIMEZONE)
    config.setdefault("ARTIFACT_ID", "linkedin-content-pipeline")

    return config


# ─────────────────────────────────────────────────────────────────────────
# html_carousel_to_pngs()
# ─────────────────────────────────────────────────────────────────────────

def html_carousel_to_pngs(html_path, out_dir, slide_selector=".slide", width=DEFAULT_SLIDE_WIDTH, height=DEFAULT_SLIDE_HEIGHT):
    """Renderiza un HTML con N elementos `.slide` y captura cada uno como PNG cuadrada.

    Returns: lista ordenada de paths PNG generados.
    """
    from playwright.sync_api import sync_playwright  # import lazy

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    html_uri = f"file://{Path(html_path).resolve()}"
    png_paths = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(viewport={"width": width, "height": height})
        page = context.new_page()
        page.goto(html_uri, wait_until="networkidle")

        # Espera por fuentes web
        page.wait_for_function("document.fonts.ready")

        slides = page.query_selector_all(slide_selector)
        if not slides:
            browser.close()
            raise RuntimeError(f"No encontré elementos `{slide_selector}` en {html_path}")

        for i, slide in enumerate(slides, 1):
            png_path = out_dir / f"slide-{i:02d}.png"
            slide.screenshot(path=str(png_path), omit_background=False)
            png_paths.append(str(png_path))

        browser.close()

    return png_paths


# ─────────────────────────────────────────────────────────────────────────
# pngs_to_carousel_pdf()
# ─────────────────────────────────────────────────────────────────────────

def pngs_to_carousel_pdf(png_paths, pdf_path):
    """Combina N PNGs en un PDF de N páginas, cada página = una PNG.

    LinkedIn carousel es un PDF de hasta 10 páginas, idealmente cuadradas (1080x1080).
    """
    from PIL import Image  # import lazy

    if not png_paths:
        raise ValueError("png_paths vacío — no hay slides para combinar")

    images = []
    for p in png_paths:
        img = Image.open(p).convert("RGB")
        images.append(img)

    pdf_path = str(pdf_path)
    Path(pdf_path).parent.mkdir(parents=True, exist_ok=True)

    images[0].save(
        pdf_path,
        save_all=True,
        append_images=images[1:] if len(images) > 1 else [],
        format="PDF",
        resolution=72.0,
    )

    return pdf_path


# ─────────────────────────────────────────────────────────────────────────
# encode_pdf_base64()
# ─────────────────────────────────────────────────────────────────────────

def encode_pdf_base64(pdf_path):
    """Lee un PDF y devuelve un string base64 (sin prefijo data: ni newlines)."""
    with open(pdf_path, "rb") as f:
        return base64.b64encode(f.read()).decode("ascii")


# ─────────────────────────────────────────────────────────────────────────
# schedule_post()
# ─────────────────────────────────────────────────────────────────────────

def schedule_post(text, pdf_b64, publication_dt, config, providers=None):
    """Programa un post en Metricool con un carrusel PDF como media.

    Args:
        text: string con el post text (ya formateado, hasta 3000 chars LinkedIn).
        pdf_b64: string base64 del PDF.
        publication_dt: datetime con la fecha y hora de publicación (en TZ del config).
        config: dict de load_env().
        providers: lista de providers (default ["linkedin"]).

    Returns:
        dict con la response de Metricool. Si tiene `id`, fue éxito.

    Raises:
        requests.HTTPError si la API responde no-2xx.
    """
    import requests  # import lazy

    if providers is None:
        providers = ["linkedin"]

    if isinstance(publication_dt, str):
        publication_iso = publication_dt
    else:
        # Metricool espera ISO 8601 con segundos
        publication_iso = publication_dt.strftime("%Y-%m-%dT%H:%M:%S")

    payload = {
        "providers": [{"network": p} for p in providers],
        "text": text,
        "publicationDate": {
            "dateTime": publication_iso,
            "timezone": config.get("METRICOOL_TIMEZONE", DEFAULT_TIMEZONE),
        },
        "media": [
            {
                "name": "carousel.pdf",
                "data": pdf_b64,
            }
        ],
        "draft": False,
        "autoPublish": True,
    }

    url = f"{METRICOOL_API_BASE}{METRICOOL_SCHEDULER_PATH}"
    headers = {
        "X-Mc-Auth": config["METRICOOL_TOKEN"],
        "Content-Type": "application/json",
    }
    params = {
        "userId": config["METRICOOL_USER_ID"],
        "blogId": config["METRICOOL_BLOG_ID"],
    }

    resp = requests.post(url, headers=headers, params=params, json=payload, timeout=60)
    resp.raise_for_status()
    return resp.json()


# ─────────────────────────────────────────────────────────────────────────
# Helpers debug (CLI)
# ─────────────────────────────────────────────────────────────────────────

def list_profiles(config):
    """Lista los blogs/profiles asociados al token. Útil para encontrar blogId correcto."""
    import requests
    url = f"{METRICOOL_API_BASE}{METRICOOL_PROFILES_PATH}"
    headers = {"X-Mc-Auth": config["METRICOOL_TOKEN"]}
    params = {"userId": config["METRICOOL_USER_ID"]}
    resp = requests.get(url, headers=headers, params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


def test_credentials(config):
    """Verifica que las credenciales son válidas haciendo una llamada read-only."""
    try:
        profiles = list_profiles(config)
        print(f"✓ Credenciales OK. {len(profiles)} blogs accesibles:")
        for p in profiles[:10]:
            print(f"  - {p.get('label', '?')} (blogId={p.get('id', '?')})")
        return True
    except Exception as e:
        print(f"✗ Credenciales fallidas: {e}", file=sys.stderr)
        return False


def main():
    parser = argparse.ArgumentParser(description="Metricool low-level helpers")
    parser.add_argument("--list-profiles", action="store_true",
                        help="Lista blogs accesibles con tu token")
    parser.add_argument("--test-credentials", action="store_true",
                        help="Verifica credenciales (read-only)")
    parser.add_argument("--capture-only", metavar="HTML_PATH",
                        help="Captura PNGs de un HTML local sin publicar")
    parser.add_argument("--out-dir", default="/tmp/metricool-test",
                        help="Out dir para --capture-only")
    args = parser.parse_args()

    if args.list_profiles or args.test_credentials:
        config = load_env()
        if args.test_credentials:
            sys.exit(0 if test_credentials(config) else 1)
        if args.list_profiles:
            profiles = list_profiles(config)
            print(json.dumps(profiles, indent=2, ensure_ascii=False))
            sys.exit(0)

    if args.capture_only:
        out = html_carousel_to_pngs(args.capture_only, args.out_dir)
        print(f"✓ {len(out)} PNGs capturadas en {args.out_dir}")
        for p in out:
            print(f"  {p}")
        sys.exit(0)

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
