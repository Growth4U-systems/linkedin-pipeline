#!/usr/bin/env python3
"""
publish_due_drafts.py — Orquestador de publicación diaria.

Cada llamada:
  1. Lee OUTPUTS/drafts/*.json con date <= hoy y published=false
  2. Para cada uno:
     a. Genera carousel HTML desde el JSON (draft_to_carousel_html)
     b. Captura PNGs del HTML vía playwright (publish_to_metricool.html_carousel_to_pngs)
     c. Convierte PNGs a PDF (publish_to_metricool.pngs_to_carousel_pdf)
     d. Encode PDF en base64 (publish_to_metricool.encode_pdf_base64)
     e. Programa post en Metricool con text + media (publish_to_metricool.schedule_post)
     f. Marca JSON como published=true con metricool_id
  3. Regenera el artifact unificado
  4. Devuelve resumen para Slack DM

Dos modos (funciona igual en Claude Code y en Cowork):
  - metricool: programa el post en Metricool (necesita SCRIPTS/metricool/.env con credenciales).
  - manual: deja el texto y el carrusel PDF en OUTPUTS/listos-para-publicar/ para que lo publiques tú.
  Por defecto: metricool si hay .env con credenciales; si no, manual.
  Se fuerza con --manual o con la variable LINKEDIN_PUBLISH_MODE=manual|metricool.

Uso:
  python3 publish_due_drafts.py             # procesa los pendientes de hoy
  python3 publish_due_drafts.py --manual    # sin Metricool: deja post + PDF listos para publicar a mano
  python3 publish_due_drafts.py --dry-run   # genera PDFs pero no llama a Metricool
  python3 publish_due_drafts.py --date 2026-04-30  # fuerza fecha distinta a hoy
"""

import argparse
import json
import os
import sys
import glob
import subprocess
import tempfile
from datetime import datetime, date
from pathlib import Path


# Hacer accesible el módulo metricool del usuario
def _add_metricool_to_path(workspace_root):
    metricool_dir = os.path.join(workspace_root, 'SCRIPTS', 'metricool')
    if metricool_dir not in sys.path:
        sys.path.insert(0, metricool_dir)


def find_workspace_root():
    """Auto-detecta la carpeta del pipeline (sin hardcodes de nombre).

    Estrategia (en orden):
      1. ENV var LINKEDIN_PIPELINE_FOLDER si está set y contiene OUTPUTS/.
      2. Path relativo desde el script (asume OUTPUTS/_internal/scripts/).
      3. cwd o ancestros que contengan OUTPUTS/.
      4. Fallback: cualquier subdir de /sessions/*/mnt con OUTPUTS/.
    """
    # 1. ENV var explícita
    env_folder = os.environ.get('LINKEDIN_PIPELINE_FOLDER')
    if env_folder and os.path.isdir(os.path.join(env_folder, 'OUTPUTS')):
        return env_folder

    # 2. Path relativo desde el script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    workspace = os.path.normpath(os.path.join(script_dir, '..', '..', '..'))
    if os.path.isdir(os.path.join(workspace, 'OUTPUTS')):
        return workspace

    # 3. cwd o ancestros
    cwd = os.getcwd()
    while cwd != '/':
        if os.path.isdir(os.path.join(cwd, 'OUTPUTS', 'drafts')):
            return cwd
        cwd = os.path.dirname(cwd)

    # 4. Cualquier subdir de mounts con OUTPUTS/
    for s in glob.glob('/sessions/*/mnt/*'):
        if os.path.isdir(os.path.join(s, 'OUTPUTS', 'drafts')):
            return s

    raise RuntimeError(
        "No encuentro la carpeta del pipeline. "
        "Set LINKEDIN_PIPELINE_FOLDER env var, o ejecuta el script desde dentro de la carpeta del pipeline."
    )


def load_drafts(workspace_root):
    drafts_dir = os.path.join(workspace_root, 'OUTPUTS', 'drafts')
    if not os.path.isdir(drafts_dir):
        return []
    out = []
    for path in sorted(glob.glob(os.path.join(drafts_dir, 'd-*.json'))):
        try:
            with open(path, encoding='utf-8') as f:
                d = json.load(f)
                d['_path'] = path
                out.append(d)
        except Exception as e:
            print(f"WARN: bad json {path}: {e}", file=sys.stderr)
    return out


def filter_pending(drafts, target_date, manual=False):
    """Devuelve dict con 3 buckets: ready (a publicar), waiting (no aprobados), already_published."""
    ready = []        # approved=true, published=false, date<=hoy
    waiting = []      # approved=false, published=false, date<=hoy (necesitan aprobación)
    already_pub = []  # published=true ya
    for d in drafts:
        if d.get('published') or d.get('readyToPost'):
            already_pub.append(d)
            continue
        d_date = d.get('date', '')
        if not d_date or d_date > target_date:
            continue  # futuro, ignorar
        if d.get('approved') is True:
            ready.append(d)
        else:
            waiting.append(d)
    return {'ready': ready, 'waiting': waiting, 'already_published': already_pub}


def save_draft(draft):
    path = draft.pop('_path', None)
    if not path:
        return
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(draft, f, ensure_ascii=False, indent=2)
    draft['_path'] = path


def publish_one(draft, workspace_root, config, dry_run=False, manual=False):
    """Publica un draft completo. Return dict con resultado."""
    from publish_to_metricool import (
        html_carousel_to_pngs, pngs_to_carousel_pdf, encode_pdf_base64, schedule_post
    )

    draft_id = draft.get('id', 'unknown')
    print(f"\n📨 Procesando draft {draft_id}")
    scripts_dir = os.path.join(workspace_root, 'OUTPUTS', '_internal', 'scripts')
    work_dir = Path(tempfile.mkdtemp(prefix=f'publish_{draft_id}_'))
    html_path = work_dir / 'carousel.html'
    pdf_path = work_dir / f'{draft_id}.pdf'

    # 1. Generar HTML del carrusel
    print("  ⮕ generando HTML carrusel")
    subprocess.run([
        'python3',
        os.path.join(scripts_dir, 'draft_to_carousel_html.py'),
        draft['_path'],
        str(html_path),
    ], check=True)

    # 2. HTML → PNGs (vía playwright)
    print("  ⮕ capturando PNGs")
    pngs_dir = work_dir / 'pngs'
    pngs = html_carousel_to_pngs(str(html_path), str(pngs_dir))

    # 3. PNGs → PDF
    print("  ⮕ ensamblando PDF")
    pngs_to_carousel_pdf(pngs, str(pdf_path))

    # Copiar PDF a OUTPUTS/_internal/published-pdfs/ para histórico
    pdfs_archive = Path(workspace_root) / 'OUTPUTS' / '_internal' / 'published-pdfs'
    pdfs_archive.mkdir(parents=True, exist_ok=True)
    archived_pdf = pdfs_archive / f'{draft_id}.pdf'
    archived_pdf.write_bytes(pdf_path.read_bytes())

    if dry_run:
        print(f"  🟡 dry-run: PDF generado pero no se llama Metricool. PDF en {archived_pdf}")
        return {'id': draft_id, 'status': 'dry_run', 'pdf': str(archived_pdf)}

    if manual:
        # Sin Metricool: deja el texto y el PDF juntos para publicarlos a mano.
        if not draft.get('postText', '').strip():
            return {'id': draft_id, 'status': 'error', 'error': 'postText vacío'}
        ready_dir = Path(workspace_root) / 'OUTPUTS' / 'listos-para-publicar'
        ready_dir.mkdir(parents=True, exist_ok=True)
        name = draft.get('slug') or draft_id
        (ready_dir / f'{name}.pdf').write_bytes(pdf_path.read_bytes())
        (ready_dir / f'{name}.txt').write_text(draft.get('postText', '').strip() + '\n', encoding='utf-8')
        draft['readyToPost'] = True
        draft['readyAt'] = datetime.now().isoformat()
        draft['carouselPdf'] = str(ready_dir / f'{name}.pdf')
        save_draft(draft)
        print(f"  ✅ listo para publicar a mano: {ready_dir / name}.txt + .pdf")
        return {'id': draft_id, 'status': 'ready', 'slug': draft.get('slug'),
                'time': draft.get('time'), 'txt': str(ready_dir / f'{name}.txt'),
                'pdf': str(ready_dir / f'{name}.pdf')}

    # 4. PDF → base64
    media = encode_pdf_base64(str(pdf_path))

    # 5. Schedule en Metricool
    schedule_dt = f"{draft['date']}T{draft['time']}:00"
    timezone = config.get('METRICOOL_TIMEZONE', 'Europe/Madrid')
    print(f"  ⮕ programando en Metricool ({schedule_dt} {timezone})")
    text = draft.get('postText', '').strip()
    if not text:
        return {'id': draft_id, 'status': 'error', 'error': 'postText vacío'}

    result = schedule_post(text, media, schedule_dt, config)
    data = result.get('data', result)
    metricool_id = data.get('id')

    # 6. Marcar published
    draft['published'] = True
    draft['publishedAt'] = datetime.now().isoformat()
    draft['metricoolId'] = metricool_id
    draft['carouselPdf'] = str(archived_pdf)
    save_draft(draft)

    return {'id': draft_id, 'status': 'ok', 'metricool_id': metricool_id, 'pdf': str(archived_pdf)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dry-run', action='store_true', help='Genera PDFs pero no llama Metricool')
    parser.add_argument('--manual', action='store_true', help='Sin Metricool: deja post + PDF en OUTPUTS/listos-para-publicar/')
    parser.add_argument('--date', help='Fecha YYYY-MM-DD (default: hoy)')
    args = parser.parse_args()

    target_date = args.date or date.today().isoformat()
    workspace = find_workspace_root()
    _add_metricool_to_path(workspace)

    print(f"📅 Publish-due-drafts · target_date={target_date} · workspace={workspace}")

    # Modo: manual (sin Metricool) o metricool
    mode = os.environ.get('LINKEDIN_PUBLISH_MODE', '').lower()
    manual = args.manual or mode == 'manual'
    config = {'METRICOOL_TIMEZONE': 'Europe/Madrid'}
    if not args.dry_run and not manual:
        from publish_to_metricool import load_env
        try:
            config = load_env()
        except (FileNotFoundError, RuntimeError) as e:
            # Aunque el modo elegido sea metricool: sin credenciales no se rompe cada mañana, pasa a manual.
            print(f"ℹ️  Sin credenciales de Metricool ({e}). Paso a modo manual.")
            manual = True
    print(f"🔧 Modo: {'manual (publicas tú)' if manual else ('dry-run' if args.dry_run else 'metricool')}")

    # Find pending drafts
    all_drafts = load_drafts(workspace)
    buckets = filter_pending(all_drafts, target_date, manual=manual)
    ready = buckets['ready']
    waiting = buckets['waiting']

    print(f"📋 {len(all_drafts)} drafts totales · {len(ready)} aprobados+listos · {len(waiting)} esperando aprobación · {len(buckets['already_published'])} ya publicados")

    # Lista los waiting al chat para que el usuario sepa qué tiene pendiente de aprobar
    if waiting:
        print("\n⚠️  PENDIENTES DE APROBACIÓN para hoy:")
        for w in waiting:
            print(f"  - {w.get('id')} · {w.get('time','??:??')} · {w.get('title','sin titulo')[:60]}")
        print("  → Apruébalos en chat con: aprueba d-XXX, d-YYY  (o 'aprueba todos los pendientes')")

    if not ready:
        print("\nNada que publicar (ningún draft aprobado y due).")
        return {
            'published': [], 'errors': [],
            'waiting_approval': [{'id': w.get('id'), 'time': w.get('time'), 'title': w.get('title')} for w in waiting],
            'skipped': len(buckets['already_published']),
        }

    results = {
        'published': [], 'errors': [],
        'waiting_approval': [{'id': w.get('id'), 'time': w.get('time'), 'title': w.get('title')} for w in waiting],
        'skipped': len(buckets['already_published']),
    }
    for draft in ready:
        try:
            r = publish_one(draft, workspace, config, dry_run=args.dry_run, manual=manual)
            if r['status'] == 'ok':
                results['published'].append(r)
            elif r['status'] == 'ready':
                results.setdefault('ready_to_post', []).append(r)
            elif r['status'] == 'dry_run':
                results['published'].append(r)
            else:
                results['errors'].append(r)
        except Exception as e:
            print(f"  ❌ Error publicando {draft.get('id')}: {e}")
            results['errors'].append({'id': draft.get('id'), 'status': 'error', 'error': str(e)})

    # Regenerar artifact unificado
    print("\n🔄 Regenerando artifact unificado")
    builder = os.path.join(workspace, 'OUTPUTS', '_internal', 'scripts', 'build_artifact_html.py')
    out_html = os.path.join(workspace, 'OUTPUTS', '_internal', 'built', 'pipeline.html')
    try:
        subprocess.run(['python3', builder, out_html], check=True)
    except Exception as e:
        print(f"  ⚠️  Artifact build falló: {e}")

    # Resumen
    print("\n" + "═" * 60)
    results['mode'] = 'manual' if manual else ('dry_run' if args.dry_run else 'metricool')
    print(f"✅ {len(results['published'])} publicados · 📝 {len(results.get('ready_to_post', []))} listos para publicar a mano · ❌ {len(results['errors'])} errores")
    print("═" * 60)
    print(json.dumps(results, indent=2, ensure_ascii=False))
    return results


if __name__ == '__main__':
    main()
