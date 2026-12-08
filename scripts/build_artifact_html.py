#!/usr/bin/env python3
"""
build_artifact_html.py — Genera el HTML del artifact unificado (Pool + Calendario) con datos embebidos.

Uso:
  python3 build_artifact_html.py <output_path>

Lee SIEMPRE:
  - OUTPUTS/news/{_meta,ai-mkt,growth-cac,b2b-saas,ecommerce,positioning}.json
  - OUTPUTS/drafts/d-*.json

Escribe un HTML unificado con dos pestañas.
  - En Cowork: se sube al artifact con mcp__cowork__update_artifact(id="linkedin-content-pipeline", html_path=<output_path>, mcp_tools=[])
  - En Claude Code: el panel es el propio fichero; ábrelo en el navegador.
"""

import json
import os
import sys
import glob


def find_workspace_root():
    """Auto-detecta la carpeta del pipeline (sin hardcodes de nombre).

    Estrategia (en orden):
      1. ENV var LINKEDIN_PIPELINE_FOLDER si está set y contiene OUTPUTS/.
      2. Path relativo desde el script (asume OUTPUTS/_internal/scripts/).
      3. cwd o ancestros que contengan OUTPUTS/news y OUTPUTS/drafts.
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
        if os.path.isdir(os.path.join(cwd, 'OUTPUTS', 'news')):
            return cwd
        cwd = os.path.dirname(cwd)

    # 4. Cualquier subdir de mounts con OUTPUTS/
    for s in glob.glob('/sessions/*/mnt/*'):
        if os.path.isdir(os.path.join(s, 'OUTPUTS', 'news')) and os.path.isdir(os.path.join(s, 'OUTPUTS', 'drafts')):
            return s

    raise RuntimeError(
        "No encuentro la carpeta del pipeline. "
        "Set LINKEDIN_PIPELINE_FOLDER env var, o ejecuta el script desde dentro de la carpeta del pipeline."
    )


def load_news(workspace_root):
    out = {}
    news_dir = os.path.join(workspace_root, 'OUTPUTS', 'news')
    if not os.path.isdir(news_dir):
        return out
    for name in ['_meta', 'ai-mkt', 'growth-cac', 'b2b-saas', 'ecommerce', 'positioning']:
        path = os.path.join(news_dir, f'{name}.json')
        if os.path.isfile(path):
            try:
                with open(path, encoding='utf-8') as f:
                    out[name] = json.load(f)
            except Exception as e:
                print(f"WARN: bad json {path}: {e}", file=sys.stderr)
    return out


def load_drafts(workspace_root):
    drafts_dir = os.path.join(workspace_root, 'OUTPUTS', 'drafts')
    if not os.path.isdir(drafts_dir):
        return []
    out = []
    for path in sorted(glob.glob(os.path.join(drafts_dir, 'd-*.json'))):
        try:
            with open(path, encoding='utf-8') as f:
                out.append(json.load(f))
        except Exception as e:
            print(f"WARN: bad json {path}: {e}", file=sys.stderr)
    out.sort(key=lambda d: (d.get('date', ''), d.get('time', '')))
    return out


def load_brand(workspace_root):
    """Firma del panel desde TEMPLATES/brand.json: brand, handle, name, role. Todo opcional."""
    try:
        with open(os.path.join(workspace_root, 'TEMPLATES', 'brand.json'), encoding='utf-8') as f:
            data = json.load(f)
    except (OSError, ValueError):
        data = {}
    return {k: str(data.get(k, '')) for k in ('brand', 'handle', 'name', 'role')}


def build_unified_html(news_bundle, drafts, brand=None):
    brand = brand or {'brand': '', 'handle': '', 'name': '', 'role': ''}
    news_json = json.dumps(news_bundle, ensure_ascii=False)
    drafts_json = json.dumps(drafts, ensure_ascii=False)
    brand_json = json.dumps(brand, ensure_ascii=False).replace('</', '<\\/')
    sub = ' · '.join(x for x in (brand['name'], brand['brand']) if x)
    sub = sub.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return (TEMPLATE.replace('__NEWS_PLACEHOLDER__', news_json)
            .replace('__DRAFTS_PLACEHOLDER__', drafts_json)
            .replace('__BRAND_PLACEHOLDER__', brand_json)
            .replace('__BRAND_SUB__', sub))


TEMPLATE = r'''<!doctype html>
<script type="application/json" id="cowork-artifact-meta">
{
  "name": "Linkedin Content Pipeline",
  "schemaVersion": 1,
  "description": "Pipeline LinkedIn unificado. Pestaña Pool (25 noticias del batch diario con angulos en su voz) y Calendario (drafts redactados, vista semanal). Datos embebidos sin bridge bash. Se actualiza desde el scheduled task batch o tras redactar drafts.",
  "mcpTools": [],
  "mcpServerNames": []
}
</script>
<html lang="es">
<head>
<meta charset="utf-8">
<title>LinkedIn Content Pipeline</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  :root { color-scheme: light; --navy: #032149; --navy-2: #0a2e5c; --mint: #3ECDA5; --teal: #0FAEC1; --blue: #45B6F7; --ink: #0c1726; --ink-mut: #4a5668; --bg: #f6f8fb; --card: #ffffff; --border: #e3e8ef; --shadow: 0 1px 2px rgba(3,33,73,.06), 0 4px 12px rgba(3,33,73,.04); }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body { font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: var(--bg); color: var(--ink); line-height: 1.5; }

  header.top { background: linear-gradient(135deg, var(--navy) 0%, var(--navy-2) 100%); color: #fff; padding: 18px 24px; display: flex; align-items: center; gap: 16px; }
  header.top h1 { margin: 0; font-size: 18px; font-weight: 600; }
  header.top .sub { margin-left: auto; font-size: 13px; opacity: .75; }
  header.top .save-ind { font-size: 11px; padding: 3px 8px; border-radius: 999px; background: rgba(255,255,255,0.08); white-space: nowrap; opacity: .6; }
  .wordmark { font-weight: 800; font-size: 22px; letter-spacing: -.02em; }
  .wordmark .g { color: #fff; }
  .wordmark .m { color: var(--mint); }

  nav.tabs { background: #fff; border-bottom: 1px solid var(--border); padding: 0 24px; display: flex; gap: 4px; position: sticky; top: 0; z-index: 10; }
  nav.tabs button { background: transparent; border: 0; padding: 14px 18px; font: inherit; font-size: 13.5px; font-weight: 500; color: var(--ink-mut); cursor: pointer; border-bottom: 2px solid transparent; }
  nav.tabs button:hover { color: var(--navy); }
  nav.tabs button.active { color: var(--navy); border-bottom-color: var(--mint); font-weight: 700; }
  nav.tabs button .count { background: #eef2f7; color: var(--ink-mut); font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 99px; margin-left: 6px; }
  nav.tabs button.active .count { background: var(--mint); color: #03251a; }

  main { padding: 22px 28px 60px; max-width: 1280px; margin: 0 auto; }
  .panel { display: none; }
  .panel.active { display: block; }
  h2.panel-title { margin: 6px 0 4px; font-size: 22px; color: var(--navy); }
  .panel-lead { color: var(--ink-mut); margin: 0 0 14px; font-size: 13.5px; }
  .panel-lead code { background: #eef2f7; padding: 2px 8px; border-radius: 4px; color: var(--navy); font-size: 12.5px; }

  /* === POOL TAB === */
  .meta-bar { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; padding: 10px 14px; background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 100%); border: 1px solid #86efac; border-left: 4px solid var(--mint); border-radius: 10px; margin-bottom: 18px; font-size: 13px; }
  .meta-bar .meta-status { font-weight: 700; color: #047857; flex: 1; }
  .meta-bar .meta-info { font-size: 11.5px; color: var(--ink-mut); }
  .meta-bar code { background: rgba(0,0,0,.06); padding: 1px 6px; border-radius: 4px; font-size: 11px; }
  .filter-bar { display: flex; gap: 8px; align-items: center; margin-bottom: 14px; flex-wrap: wrap; font-size: 12px; }
  .filter-bar .fb-label { color: var(--ink-mut); font-weight: 600; }
  .filter-bar .fb-chip { padding: 4px 10px; border: 1px solid var(--border); border-radius: 99px; cursor: pointer; font-weight: 600; color: var(--ink); background: #fff; }
  .filter-bar .fb-chip:hover { border-color: var(--navy); }
  .filter-bar .fb-chip.active { background: var(--navy); color: #fff; border-color: var(--navy); }
  .sectors-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(560px, 1fr)); gap: 18px; }
  .sector-card { background: #fff; border: 1px solid var(--border); border-left: 4px solid var(--sector-color, var(--mint)); border-radius: 12px; padding: 16px 18px; box-shadow: var(--shadow); }
  .sector-card .sector-head { display: flex; align-items: center; gap: 10px; margin-bottom: 4px; }
  .sector-card .sector-tag { font-size: 10px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; padding: 3px 9px; border-radius: 99px; background: var(--sector-color, var(--mint)); color: #fff; }
  .sector-card .sector-label { font-weight: 700; font-size: 15px; color: var(--navy); flex: 1; }
  .sector-card .sector-count { font-size: 11px; color: var(--ink-mut); font-weight: 600; }
  .sector-card .sector-desc { font-size: 12px; color: var(--ink-mut); margin: 0 0 12px; }
  .news-list { display: flex; flex-direction: column; gap: 10px; }
  .news-item { padding: 12px 14px; border: 1px solid var(--border); border-radius: 10px; background: #fff; }
  .news-item:hover { border-color: var(--navy); }
  .news-item .news-num { display: inline-block; min-width: 22px; height: 22px; line-height: 22px; text-align: center; background: var(--navy); color: var(--mint); border-radius: 99px; font-size: 11px; font-weight: 700; margin-right: 8px; }
  .news-item .news-title { font-weight: 600; font-size: 13.5px; line-height: 1.35; margin-bottom: 4px; color: var(--ink); display: inline; }
  .news-item .news-meta { font-size: 10.5px; color: var(--teal); font-weight: 600; text-transform: uppercase; letter-spacing: .04em; margin: 4px 0 6px; }
  .news-item .news-summary { font-size: 12px; color: var(--ink-mut); line-height: 1.5; margin-bottom: 8px; }
  .news-item .news-angle { font-size: 12.5px; color: var(--ink); line-height: 1.55; padding: 9px 11px; background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 100%); border-left: 3px solid var(--mint); border-radius: 0 6px 6px 0; margin-bottom: 8px; }
  .news-item .news-angle .na-label { font-size: 10px; font-weight: 700; color: #047857; text-transform: uppercase; letter-spacing: .06em; margin-bottom: 3px; display: block; }
  .news-item .news-actions { display: flex; gap: 6px; align-items: center; }
  .news-item .news-url { padding: 3px 10px; font-size: 10.5px; color: var(--teal); text-decoration: none; border: 1px solid var(--border); border-radius: 6px; font-weight: 600; }
  .news-item .news-url:hover { border-color: var(--teal); background: #f0fdfd; }

  /* === CALENDAR TAB === */
  .week-nav { display: flex; align-items: center; gap: 12px; margin-bottom: 14px; }
  .week-nav .month-label { font-size: 18px; font-weight: 700; color: var(--navy); flex: 1; }
  .week-nav button { background: #fff; border: 1px solid var(--border); padding: 6px 12px; border-radius: 6px; font: inherit; font-size: 13px; cursor: pointer; color: var(--ink); }
  .week-nav button:hover { border-color: var(--navy); }
  .week-grid { display: grid; grid-template-columns: repeat(5, 1fr); background: #fff; border: 1px solid var(--border); border-radius: 12px; overflow: hidden; box-shadow: var(--shadow); }
  .day-cell { border-right: 1px solid var(--border); padding: 14px 12px; min-height: 220px; display: flex; flex-direction: column; }
  .day-cell:last-child { border-right: 0; }
  .day-cell.today { background: #fbfcfe; box-shadow: inset 3px 0 0 var(--mint); }
  .day-cell .day-name { font-size: 10px; text-transform: uppercase; color: var(--ink-mut); letter-spacing: 0.05em; font-weight: 700; }
  .day-cell .day-num { font-weight: 700; font-size: 20px; color: var(--navy); margin: 2px 0 12px; }
  .day-cell.today .day-num { color: var(--mint); }
  .day-cell .day-empty { font-size: 11px; color: #c4cdd6; text-align: center; padding: 18px 0; }
  .draft-tile { background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 8px; margin-bottom: 10px; cursor: pointer; box-shadow: 0 1px 3px rgba(3,33,73,.06); }
  .draft-tile:hover { border-color: var(--navy); }
  .draft-tile .tile-cover { aspect-ratio: 1/1; background: linear-gradient(155deg, #02132a, var(--navy)); border-radius: 6px; padding: 8px; color: #fff; position: relative; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; }
  .draft-tile .tile-cover::before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 3px; background: linear-gradient(180deg, var(--mint), var(--teal)); }
  .draft-tile .tile-cover .tile-badge { font-size: 7px; font-weight: 700; text-transform: uppercase; color: var(--mint); letter-spacing: 0.05em; }
  .draft-tile .tile-cover .tile-cover-title { font-size: 10.5px; font-weight: 800; line-height: 1.2; }
  .draft-tile .tile-cover .tile-cover-foot { font-size: 7px; color: rgba(255,255,255,.45); font-weight: 600; text-transform: uppercase; }
  .draft-tile .tile-title { font-size: 11.5px; font-weight: 600; line-height: 1.3; margin: 8px 2px 4px; color: var(--ink); display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
  .draft-tile .tile-slug { font-size: 9.5px; font-family: Menlo, monospace; color: var(--teal); padding: 2px 6px; background: #f0fdfd; border-radius: 4px; display: inline-block; margin: 0 2px 6px; max-width: calc(100% - 4px); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .draft-tile .tile-meta { display: flex; gap: 6px; align-items: center; padding: 0 2px; font-size: 10px; color: var(--ink-mut); }
  .draft-tile .tile-time { font-weight: 700; color: var(--navy); }
  .status-pill { padding: 1px 7px; border-radius: 99px; font-size: 9px; font-weight: 700; text-transform: uppercase; }
  .status-pill.borrador { background: #fef3c7; color: #92400e; }
  .status-pill.aprobado { background: #dbeafe; color: #1e40af; }
  .status-pill.publicado { background: var(--mint); color: #03251a; }
  .backlog-section { margin-bottom: 18px; background: #fff; border: 1px solid var(--border); border-radius: 12px; box-shadow: var(--shadow); overflow: hidden; }
  .backlog-toggle { width: 100%; background: linear-gradient(135deg, #fef3c7 0%, #fffbeb 100%); border: 0; border-bottom: 1px solid var(--border); padding: 14px 18px; cursor: pointer; display: flex; align-items: center; gap: 12px; font: inherit; }
  .backlog-toggle .bt-arrow { font-size: 14px; color: var(--navy); transition: transform .2s; }
  .backlog-toggle.expanded .bt-arrow { transform: rotate(90deg); }
  .backlog-toggle .bt-title { font-weight: 700; color: var(--navy); flex: 1; text-align: left; font-size: 14px; }
  .backlog-toggle .bt-count { background: #92400e; color: #fef3c7; font-size: 11px; font-weight: 700; padding: 2px 9px; border-radius: 99px; }
  .backlog-list { padding: 14px 18px; display: none; flex-wrap: wrap; gap: 12px; }
  .backlog-section.expanded .backlog-list { display: flex; }
  .backlog-tile { width: 220px; background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 10px; cursor: pointer; transition: all .12s; }
  .backlog-tile:hover { border-color: var(--navy); transform: translateY(-1px); box-shadow: 0 3px 10px rgba(3,33,73,.10); }
  .empty-state { text-align: center; padding: 80px 24px; color: var(--ink-mut); font-size: 14px; background: #fff; border: 1px dashed var(--border); border-radius: 12px; line-height: 1.7; }
  .empty-state .es-big { font-size: 32px; margin-bottom: 12px; }
  .empty-state code { background: #eef2f7; padding: 2px 8px; border-radius: 4px; color: var(--navy); font-size: 12.5px; }
  .below-row { display: grid; grid-template-columns: 420px 1fr; gap: 22px; margin-top: 24px; }
  .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 16px 18px; box-shadow: var(--shadow); }
  .card h3 { margin: 0 0 12px; font-size: 13px; font-weight: 700; color: var(--navy); text-transform: uppercase; letter-spacing: 0.04em; }
  .stats { display: flex; flex-direction: column; gap: 12px; font-size: 13px; color: var(--ink-mut); }
  .stats .stat-row { display: flex; justify-content: space-between; align-items: center; padding: 6px 0; border-bottom: 1px dashed var(--border); }
  .stats .stat-row:last-child { border-bottom: 0; }
  .stats .stat-val { font-weight: 700; color: var(--navy); font-size: 15px; }

  /* === MODAL === */
  .modal-bg { position: fixed; inset: 0; background: rgba(3,23,38,.65); z-index: 100; display: none; align-items: center; justify-content: center; padding: 30px; }
  .modal-bg.open { display: flex; }
  .modal-body { background: #fff; border-radius: 14px; max-width: 940px; width: 100%; max-height: 92vh; overflow: auto; }
  .modal-head { display: flex; align-items: center; padding: 14px 20px; border-bottom: 1px solid var(--border); gap: 10px; }
  .modal-head h3 { margin: 0; flex: 1; font-size: 16px; color: var(--navy); }
  .modal-close { background: transparent; border: 0; font-size: 24px; cursor: pointer; color: var(--ink-mut); padding: 0 4px; }
  .modal-content { padding: 22px; }
  .modal-cols { display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }
  @media (max-width: 880px) { .modal-cols { grid-template-columns: 1fr; } }
  .slide { aspect-ratio: 1/1; width: 100%; max-width: 420px; margin: 0 auto 16px; border-radius: 16px; background: linear-gradient(155deg, #041a3a, var(--navy)); color: #fff; padding: 38px 36px 30px; position: relative; display: flex; flex-direction: column; justify-content: space-between; overflow: hidden; box-shadow: 0 16px 48px rgba(3,33,73,.30); }
  .slide::after { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 4px; background: linear-gradient(180deg, var(--mint), var(--teal), var(--blue)); }
  .slide .brand-top { display: inline-flex; align-items: center; gap: 6px; font-size: 9.5px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--mint); padding: 4px 10px; border: 1px solid rgba(62,205,165,.35); border-radius: 99px; background: rgba(62,205,165,.08); align-self: flex-start; }
  .slide .brand-top .dot { width: 6px; height: 6px; background: var(--mint); border-radius: 50%; }
  .slide .s-title { font-size: 30px; font-weight: 800; letter-spacing: -0.025em; line-height: 1.12; margin: 0; }
  .slide .s-sub { font-size: 16px; color: rgba(255,255,255,.78); margin-top: 10px; }
  .slide .s-text { font-size: 17px; line-height: 1.42; color: rgba(255,255,255,.94); white-space: pre-line; }
  .slide .s-body-wrap { display: flex; flex-direction: column; gap: 14px; flex: 1; justify-content: center; }
  .slide .s-foot { display: flex; align-items: center; justify-content: space-between; font-size: 10px; color: rgba(255,255,255,.55); padding-top: 14px; border-top: 1px solid rgba(255,255,255,.08); }
  .slide .s-num { position: absolute; top: 22px; right: 26px; font-size: 40px; font-weight: 800; color: transparent; -webkit-text-stroke: 1.2px rgba(62,205,165,.42); }
  .slide.cover .s-title { font-size: 38px; line-height: 1.05; }
  .slide.cta .s-title { color: var(--mint); font-size: 28px; }
  .slide.cta .s-text { font-size: 18px; padding: 14px 16px; border-left: 3px solid var(--mint); background: rgba(62,205,165,.08); border-radius: 0 10px 10px 0; }
  .slide-nav { display: flex; align-items: center; justify-content: space-between; gap: 10px; max-width: 420px; margin: 0 auto; }
  .slide-nav .indicator { font-size: 11px; color: var(--ink-mut); font-weight: 600; }
  .slide-nav .dots { display: flex; gap: 5px; flex: 1; justify-content: center; }
  .slide-nav .dots span { width: 6px; height: 6px; background: #d5dbe3; border-radius: 50%; }
  .slide-nav .dots span.on { background: var(--navy); }
  .slide-nav button { background: #fff; border: 1px solid var(--border); padding: 4px 10px; border-radius: 6px; font: inherit; font-size: 13px; cursor: pointer; color: var(--ink); font-weight: 700; }
  .pub-linkedin { background: #fff; border: 1px solid #dcdfe4; border-radius: 10px; padding: 14px 16px; }
  .pub-linkedin .li-header { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 10px; }
  .pub-linkedin .li-avatar { width: 42px; height: 42px; border-radius: 50%; background: linear-gradient(135deg, var(--navy), var(--navy-2)); color: var(--mint); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 18px; flex-shrink: 0; }
  .pub-linkedin .li-name { font-weight: 700; font-size: 13px; }
  .pub-linkedin .li-title { font-size: 11px; color: var(--ink-mut); margin-top: 1px; }
  .pub-linkedin .li-when { font-size: 10.5px; color: var(--ink-mut); margin-top: 3px; }
  .pub-linkedin .li-body { font-size: 13px; line-height: 1.55; white-space: pre-wrap; max-height: 320px; overflow-y: auto; padding: 4px 2px; }
  .pub-linkedin .li-carousel-hint { margin-top: 12px; padding: 8px 12px; background: #f6f8fb; border: 1px dashed #b8c5d3; border-radius: 8px; display: flex; align-items: center; gap: 8px; font-size: 11.5px; color: var(--ink-mut); }
  .pub-linkedin .li-carousel-hint .li-cs-icon { width: 24px; height: 24px; border-radius: 50%; background: var(--navy); color: var(--mint); display: inline-flex; align-items: center; justify-content: center; font-size: 10px; flex-shrink: 0; }
  .modal-actions { display: flex; gap: 10px; padding: 14px 22px 22px; border-top: 1px solid var(--border); margin-top: 16px; align-items: center; flex-wrap: wrap; }
  .modal-actions .modal-meta { font-size: 12px; color: var(--ink-mut); flex: 1; }
  .modal-actions .modal-meta strong { color: var(--ink); }
  .modal-actions button { padding: 8px 14px; border-radius: 6px; font: inherit; font-size: 12.5px; font-weight: 600; border: 1px solid var(--border); background: #fff; color: var(--ink); cursor: pointer; }
  .modal-actions button.publish-btn { background: var(--mint); border-color: var(--mint); color: #03251a; font-weight: 700; }
  .modal-actions button.publish-btn.is-published { background: #eef2f7; border-color: var(--border); color: var(--ink-mut); }

  @media (max-width: 880px) {
    .sectors-grid { grid-template-columns: 1fr; }
    .week-grid { grid-template-columns: repeat(2, 1fr); }
    .below-row { grid-template-columns: 1fr; }
    main { padding: 16px 12px 60px; }
    header.top .sub { display: none; }
  }
  @media (max-width: 520px) {
    .week-grid { grid-template-columns: 1fr; }
  }
</style>
</head>
<body>
<header class="top">
  <span class="wordmark"><span class="g">growth</span><span class="m">4u</span></span>
  <h1>Content Pipeline</h1>
  <span class="save-ind">datos embebidos</span>
  <div class="sub">__BRAND_SUB__</div>
</header>

<nav class="tabs" id="tabs">
  <button data-tab="pool" class="active">Pool de noticias <span class="count" id="poolCount">0</span></button>
  <button data-tab="cal">Calendario <span class="count" id="calCount">0</span></button>
</nav>

<main>
  <!-- POOL TAB -->
  <section id="panel-pool" class="panel active">
    <h2 class="panel-title">Pool de noticias del día</h2>
    <p class="panel-lead">Para curar las que quieres convertir en drafts, di <code>"que tenemos hoy"</code> en el chat. Para refrescar el batch, di <code>"actualiza el news pool"</code>.</p>
    <div id="metaBar" class="meta-bar">
      <div class="meta-status" id="metaStatus">--</div>
      <div class="meta-info" id="metaInfo">--</div>
    </div>
    <div class="filter-bar">
      <span class="fb-label">Filtrar sector:</span>
      <button class="fb-chip active" data-sec="all">Todos</button>
      <button class="fb-chip" data-sec="ai-mkt">AI/MKT</button>
      <button class="fb-chip" data-sec="growth-cac">Growth</button>
      <button class="fb-chip" data-sec="b2b-saas">SaaS</button>
      <button class="fb-chip" data-sec="ecommerce">Ecom</button>
      <button class="fb-chip" data-sec="positioning">Pos</button>
    </div>
    <div id="sectorsGrid" class="sectors-grid"></div>
  </section>

  <!-- CALENDAR TAB -->
  <section id="panel-cal" class="panel">
    <h2 class="panel-title">Calendario editorial</h2>
    <p class="panel-lead">Drafts redactados desde el chat por <code>linkedin-pipeline-redactor</code>. Lectura pura — para añadir drafts nuevos, di <code>"que tenemos hoy"</code> y elige números.</p>
    <div class="week-nav">
      <div class="month-label" id="monthLabel">--</div>
      <button data-shift="-1">‹ Semana ant.</button>
      <button data-shift="0">Hoy</button>
      <button data-shift="1">Semana sig. ›</button>
    </div>
    <div id="backlogSection" class="backlog-section" style="display:none">
      <button type="button" class="backlog-toggle" id="backlogToggle">
        <span class="bt-arrow">▶</span>
        <span class="bt-title">Backlog · drafts sin programar</span>
        <span class="bt-count" id="backlogCount">0</span>
      </button>
      <div class="backlog-list" id="backlogList"></div>
    </div>
    <div id="emptyState" class="empty-state" style="display:none">
      <div class="es-big">📅</div>
      <div>Sin drafts en esta semana.</div>
      <div style="margin-top:10px">Di <code>"que tenemos hoy"</code> en el chat y elige las noticias que quieres redactar.</div>
    </div>
    <div class="week-grid" id="weekGrid"></div>
    <div class="below-row">
      <div class="card"><h3>Resumen del pipeline</h3><div class="stats" id="stats"></div></div>
      <div class="card"><h3>Cadencia</h3><div style="font-size:13px;color:var(--ink-mut);line-height:1.7">Martes <strong style="color:var(--navy)">09:30</strong> · Miércoles <strong style="color:var(--navy)">08:45</strong> · Jueves <strong style="color:var(--navy)">09:15</strong><br>Viernes <strong style="color:var(--navy)">10:00</strong> opcional si batch >3</div></div>
    </div>
  </section>
</main>

<div class="modal-bg" id="modal">
  <div class="modal-body">
    <div class="modal-head"><h3 id="modalTitle">Draft</h3><button class="modal-close" data-action="close">×</button></div>
    <div class="modal-content">
      <div class="modal-cols">
        <div>
          <div id="slideHost"></div>
          <div class="slide-nav"><button data-action="prev">‹</button><span class="indicator" id="slideInd">1/9</span><div class="dots" id="slideDots"></div><button data-action="next">›</button></div>
        </div>
        <div><div id="liPreview"></div></div>
      </div>
    </div>
    <div class="modal-actions">
      <div class="modal-meta" id="modalMeta">--</div>
      <button id="publishBtn" class="publish-btn" data-action="publish">Marcar publicado</button>
      <button data-action="close">Cerrar</button>
    </div>
  </div>
</div>

<script>
const SECTORS = [
  {"id":"ai-mkt","label":"AI + Marketing","tag":"AI/MKT","color":"#A855F7","desc":"AI tools, features, content strategy."},
  {"id":"growth-cac","label":"Growth & CAC","tag":"GROWTH","color":"#0FAEC1","desc":"Acquisition, paid media, atribucion."},
  {"id":"b2b-saas","label":"B2B SaaS","tag":"SAAS","color":"#3ECDA5","desc":"PLG, activacion, retencion, pricing."},
  {"id":"ecommerce","label":"Ecommerce","tag":"ECOM","color":"#45B6F7","desc":"DTC, CRO, ad platforms, retention."},
  {"id":"positioning","label":"Positioning","tag":"POS","color":"#FF8A4C","desc":"Category creation, narrative, homepage."}
];

const NEWS = __NEWS_PLACEHOLDER__;
const DRAFTS = __DRAFTS_PLACEHOLDER__;
const BRAND = __BRAND_PLACEHOLDER__;
const HASHTAGS_PREVIEW = "#growth #marketingdigital #B2B";
const DAY_NAMES = ['Lunes','Martes','Miércoles','Jueves','Viernes'];
const MONTH_NAMES = ['Enero','Febrero','Marzo','Abril','Mayo','Junio','Julio','Agosto','Septiembre','Octubre','Noviembre','Diciembre'];

let activeFilter = "all";
let weekOffset = 0;
let currentDraftId = null;
let currentSlideIdx = 0;
let publishedLocal = new Map();

function _esc(s) { return String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }
function _fmtDate(iso) {
  if (!iso) return "--";
  try { const d = new Date(iso); return d.toLocaleDateString("es-ES", { day: "numeric", month: "short", year: "numeric" }) + " · " + d.toLocaleTimeString("es-ES", { hour: "2-digit", minute: "2-digit" }); }
  catch (e) { return iso; }
}

// === Tab handling ===
function setTab(id) {
  document.querySelectorAll('nav.tabs button').forEach(b => b.classList.toggle('active', b.dataset.tab === id));
  document.querySelectorAll('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + id));
  window.scrollTo(0, 0);
}
document.querySelectorAll('nav.tabs button').forEach(b => b.addEventListener('click', () => setTab(b.dataset.tab)));

// === Counts in tab labels ===
function updateTabCounts() {
  const META = NEWS._meta;
  document.getElementById("poolCount").textContent = META ? META.totalItems : "0";
  document.getElementById("calCount").textContent = DRAFTS.length;
}

// === POOL render ===
function renderPool() {
  const META = NEWS._meta || null;
  if (META) {
    document.getElementById("metaStatus").textContent = "Batch del " + _fmtDate(META.generatedAt) + " · " + META.totalItems + " noticias";
    document.getElementById("metaInfo").innerHTML = (META.sectors || []).map(s => "<code>" + s.id + ":" + s.count + "</code>").join(" · ");
  } else {
    document.getElementById("metaStatus").textContent = "Sin batch todavia. Pulsa 'Run now' en el scheduled task daily-linkedin-news-batch.";
    document.getElementById("metaInfo").innerHTML = "";
  }

  const indexMap = {};
  let counter = 0;
  for (const s of SECTORS) {
    const data = NEWS[s.id]; const items = (data && data.items) || [];
    for (const it of items) { counter++; indexMap[it.id] = counter; }
  }

  const filtered = activeFilter === "all" ? SECTORS : SECTORS.filter(s => s.id === activeFilter);
  const grid = document.getElementById("sectorsGrid");
  grid.innerHTML = filtered.map(s => {
    const data = NEWS[s.id] || {items: [], error: null};
    const items = data.items || []; const error = data.error;
    const head = '<div class="sector-head"><span class="sector-tag" style="background:' + s.color + '">' + _esc(s.tag) + '</span><span class="sector-label">' + _esc(s.label) + '</span><span class="sector-count">' + items.length + '/5</span></div><div class="sector-desc">' + _esc(s.desc) + '</div>';
    let body;
    if (error || items.length === 0) {
      body = '<div style="font-size:12px;color:var(--ink-mut);padding:18px 14px;background:#fafbfc;border:1px dashed var(--border);border-radius:8px;text-align:center">' + (error || "Sin noticias frescas hoy") + '</div>';
    } else {
      body = '<div class="news-list">' + items.map(n => {
        const num = indexMap[n.id] || "?";
        return '<div class="news-item">' +
          '<div><span class="news-num">' + num + '</span><span class="news-title">' + _esc(n.title) + '</span></div>' +
          '<div class="news-meta">' + _esc(n.source) + ' · ' + _esc(n.date) + '</div>' +
          '<div class="news-summary">' + _esc(n.summary) + '</div>' +
          (n.proposedAngle ? '<div class="news-angle"><span class="na-label">Angulo propuesto</span>' + _esc(n.proposedAngle) + '</div>' : "") +
          (n.url ? '<div class="news-actions"><a href="' + _esc(n.url) + '" target="_blank" rel="noopener" class="news-url">leer fuente →</a></div>' : "") +
        '</div>';
      }).join("") + '</div>';
    }
    return '<div class="sector-card" style="--sector-color:' + s.color + '">' + head + body + '</div>';
  }).join("");
}
document.querySelectorAll(".fb-chip").forEach(c => c.addEventListener("click", () => {
  activeFilter = c.dataset.sec;
  document.querySelectorAll(".fb-chip").forEach(b => b.classList.toggle("active", b === c));
  renderPool();
}));

// === CALENDAR render ===
function getWeekStart(offset) {
  const today = new Date(); const dow = today.getDay();
  const diffToMonday = dow === 0 ? -6 : (1 - dow);
  return new Date(today.getFullYear(), today.getMonth(), today.getDate() + diffToMonday + (offset*7));
}
function isoDate(d) { return d.getFullYear() + '-' + String(d.getMonth()+1).padStart(2,'0') + '-' + String(d.getDate()).padStart(2,'0'); }
function todayISO() { return isoDate(new Date()); }
function isPublished(d) { if (publishedLocal.has(d.id)) return publishedLocal.get(d.id); return !!d.published; }
function draftState(d) {
  if (isPublished(d)) return 'publicado';
  if (d.approved === true) return 'aprobado';
  return 'borrador';
}
function isBacklog(d) { return !d.date || d.date === '' || d.date === null; }

function renderHeader() {
  const monday = getWeekStart(weekOffset);
  const friday = new Date(monday); friday.setDate(monday.getDate() + 4);
  const m1 = MONTH_NAMES[monday.getMonth()]; const m2 = MONTH_NAMES[friday.getMonth()];
  let label = monday.getMonth() === friday.getMonth()
    ? (monday.getDate() + '–' + friday.getDate() + ' ' + m1 + ' ' + monday.getFullYear())
    : (monday.getDate() + ' ' + m1 + ' – ' + friday.getDate() + ' ' + m2 + ' ' + monday.getFullYear());
  if (weekOffset === 0) label += ' · esta semana';
  else if (weekOffset === -1) label += ' · semana ant.';
  else if (weekOffset === 1) label += ' · semana sig.';
  document.getElementById('monthLabel').textContent = label;
}
function _tileHTML(d) {
  const cover = (d.slides && d.slides[0]) || {title: d.title || 'Sin titulo'};
  const state = draftState(d);
  const stateLabel = state === 'borrador' ? 'sin aprobar' : state;
  return '<div class="draft-tile" data-id="' + _esc(d.id) + '">' +
    '<div class="tile-cover"><div class="tile-badge">' + _esc(BRAND.brand) + '</div><div class="tile-cover-title">' + _esc(cover.title || '') + '</div><div class="tile-cover-foot">Cover · 1/' + ((d.slides||[]).length || '?') + '</div></div>' +
    '<div class="tile-title">' + _esc(d.title || cover.title || '') + '</div>' +
    (d.slug ? '<div class="tile-slug" title="Di esto en chat: aprueba ' + _esc(d.slug) + '">→ ' + _esc(d.slug) + '</div>' : '') +
    '<div class="tile-meta"><span class="tile-time">' + _esc(d.time || '') + '</span><span class="status-pill ' + state + '">' + stateLabel + '</span></div>' +
  '</div>';
}
function _backlogTileHTML(d) {
  const cover = (d.slides && d.slides[0]) || {title: d.title || 'Sin titulo'};
  const state = draftState(d);
  const stateLabel = state === 'borrador' ? 'sin aprobar' : state;
  return '<div class="draft-tile backlog-tile" data-id="' + _esc(d.id) + '">' +
    '<div class="tile-cover"><div class="tile-badge">' + _esc(BRAND.brand) + '</div><div class="tile-cover-title">' + _esc(cover.title || '') + '</div><div class="tile-cover-foot">Cover · 1/' + ((d.slides||[]).length || '?') + '</div></div>' +
    '<div class="tile-title">' + _esc(d.title || cover.title || '') + '</div>' +
    (d.slug ? '<div class="tile-slug" title="Di esto en chat: aprueba ' + _esc(d.slug) + '">→ ' + _esc(d.slug) + '</div>' : '') +
    '<div class="tile-meta"><span class="tile-time" style="color:#92400e">sin fecha</span><span class="status-pill ' + state + '">' + stateLabel + '</span></div>' +
  '</div>';
}
function renderBacklog() {
  const backlog = DRAFTS.filter(isBacklog);
  const section = document.getElementById('backlogSection');
  const list = document.getElementById('backlogList');
  const counter = document.getElementById('backlogCount');
  if (backlog.length === 0) { section.style.display = 'none'; return; }
  section.style.display = 'block';
  counter.textContent = backlog.length;
  list.innerHTML = backlog.map(_backlogTileHTML).join('');
}
function renderWeek() {
  const empty = document.getElementById('emptyState');
  const grid = document.getElementById('weekGrid');
  const scheduledDrafts = DRAFTS.filter(d => !isBacklog(d));
  if (scheduledDrafts.length === 0) { grid.style.display = 'none'; empty.style.display = 'block'; return; }
  empty.style.display = 'none'; grid.style.display = 'grid';
  const monday = getWeekStart(weekOffset); const today = todayISO();
  const cells = [];
  for (let i = 0; i < 5; i++) {
    const d = new Date(monday); d.setDate(monday.getDate() + i);
    const iso = isoDate(d); const isToday = iso === today;
    const drafts = scheduledDrafts.filter(x => x.date === iso);
    const tilesHTML = drafts.length ? drafts.map(_tileHTML).join('') : '<div class="day-empty">—</div>';
    cells.push('<div class="day-cell ' + (isToday ? 'today' : '') + '"><div class="day-name">' + DAY_NAMES[i] + '</div><div class="day-num">' + d.getDate() + '</div>' + tilesHTML + '</div>');
  }
  grid.innerHTML = cells.join('');
}
function renderStats() {
  const total = DRAFTS.length;
  const pub = DRAFTS.filter(d => isPublished(d)).length;
  const today = todayISO();
  const futuros = DRAFTS.filter(d => d.date >= today && !isPublished(d)).length;
  document.getElementById('stats').innerHTML =
    '<div class="stat-row"><span>Drafts totales</span><span class="stat-val">' + total + '</span></div>' +
    '<div class="stat-row"><span>Programados</span><span class="stat-val">' + (total - pub) + '</span></div>' +
    '<div class="stat-row"><span>Publicados</span><span class="stat-val">' + pub + '</span></div>' +
    '<div class="stat-row"><span>Futuros</span><span class="stat-val">' + futuros + '</span></div>';
}
function slideHTML(s, idx) {
  const nBig = String(idx+1).padStart(2,'0');
  const foot = '<div class="s-foot"><span style="font-weight:700;color:#fff">' + _esc(BRAND.brand) + '</span><span>' + _esc(BRAND.handle) + '</span></div>';
  if (s.type === 'cover') return '<div class="slide cover"><div class="s-num">' + nBig + '</div><div class="brand-top"><span class="dot"></span>' + _esc(BRAND.brand) + '</div><div class="s-body-wrap"><div class="s-title">' + _esc(s.title) + '</div>' + (s.sub ? '<div class="s-sub">' + _esc(s.sub) + '</div>' : '') + '</div>' + foot + '</div>';
  if (s.type === 'cta') return '<div class="slide cta"><div class="s-num">' + nBig + '</div><div class="brand-top"><span class="dot"></span>Tu turno</div><div class="s-body-wrap"><div class="s-title">' + _esc(s.title) + '</div><div class="s-text">' + _esc(s.text) + '</div></div>' + foot + '</div>';
  return '<div class="slide"><div class="s-num">' + nBig + '</div><div class="brand-top"><span class="dot"></span>' + _esc(s.title || '') + '</div><div class="s-body-wrap"><div class="s-text">' + _esc(s.text || '') + '</div></div>' + foot + '</div>';
}
function openDraft(id) {
  const d = DRAFTS.find(x => x.id === id); if (!d) return;
  currentDraftId = id; currentSlideIdx = 0;
  document.getElementById('modalTitle').innerHTML = _esc(d.title || '(sin titulo)') + (d.slug ? ' <span style="font-family:Menlo,monospace;font-size:11px;color:var(--teal);background:#f0fdfd;padding:2px 8px;border-radius:4px;margin-left:8px;font-weight:500">→ ' + _esc(d.slug) + '</span>' : '');
  document.getElementById('slideDots').innerHTML = (d.slides||[]).map((_,i) => '<span class="' + (i===0?'on':'') + '"></span>').join('');
  renderSlide();
  const dayName = d.day || (d.date ? new Date(d.date).toLocaleDateString('es-ES', { weekday: 'long' }) : '');
  document.getElementById('liPreview').innerHTML = '<div class="pub-linkedin"><div class="li-header"><div class="li-avatar">' + _esc((BRAND.name || '?').charAt(0)) + '</div><div><div class="li-name">' + _esc(BRAND.name) + '</div><div class="li-title">' + _esc([BRAND.role, BRAND.brand].filter(Boolean).join(' · ')) + '</div><div class="li-when">Programado · ' + _esc(dayName) + ' ' + _esc(d.time||'') + ' · ' + HASHTAGS_PREVIEW + '</div></div></div><div class="li-body">' + _esc(d.postText || '') + '</div><div class="li-carousel-hint"><span class="li-cs-icon">▶</span><span>Carrusel ' + ((d.slides||[]).length) + ' slides</span></div></div>';
  document.getElementById('modalMeta').innerHTML = '<strong>' + _esc(d.userTake || '—') + '</strong> · anclaje: <strong>' + _esc(d.userAnclaje || '—') + '</strong> · CTA: <strong>' + _esc(d.cta || '—') + '</strong>';
  updatePublishBtn();
  document.getElementById('modal').classList.add('open');
}
function renderSlide() {
  const d = DRAFTS.find(x => x.id === currentDraftId); if (!d || !d.slides) return;
  document.getElementById('slideHost').innerHTML = slideHTML(d.slides[currentSlideIdx], currentSlideIdx);
  document.getElementById('slideInd').textContent = (currentSlideIdx+1) + '/' + d.slides.length;
  document.querySelectorAll('#slideDots span').forEach((el, i) => el.classList.toggle('on', i === currentSlideIdx));
}
function updatePublishBtn() {
  const d = DRAFTS.find(x => x.id === currentDraftId); if (!d) return;
  const btn = document.getElementById('publishBtn'); const pub = isPublished(d);
  btn.textContent = pub ? 'Publicado · desmarcar' : 'Marcar publicado';
  btn.classList.toggle('is-published', pub);
}

document.getElementById('weekGrid').addEventListener('click', e => {
  const tile = e.target.closest('.draft-tile'); if (tile) openDraft(tile.dataset.id);
});
document.getElementById('backlogList').addEventListener('click', e => {
  const tile = e.target.closest('.draft-tile'); if (tile) openDraft(tile.dataset.id);
});
document.getElementById('backlogToggle').addEventListener('click', e => {
  const sec = document.getElementById('backlogSection');
  const tog = document.getElementById('backlogToggle');
  sec.classList.toggle('expanded');
  tog.classList.toggle('expanded');
});
document.querySelectorAll('.week-nav button').forEach(b => b.addEventListener('click', () => {
  const sh = parseInt(b.dataset.shift, 10); if (sh === 0) weekOffset = 0; else weekOffset += sh;
  renderHeader(); renderWeek();
}));
document.getElementById('modal').addEventListener('click', e => {
  if (e.target.id === 'modal') { document.getElementById('modal').classList.remove('open'); currentDraftId = null; return; }
  const action = e.target.dataset && e.target.dataset.action;
  if (action === 'close') { document.getElementById('modal').classList.remove('open'); currentDraftId = null; }
  else if (action === 'next') { const d = DRAFTS.find(x => x.id === currentDraftId); if (d && currentSlideIdx < (d.slides||[]).length - 1) { currentSlideIdx++; renderSlide(); } }
  else if (action === 'prev') { if (currentSlideIdx > 0) { currentSlideIdx--; renderSlide(); } }
  else if (action === 'publish') { const d = DRAFTS.find(x => x.id === currentDraftId); if (d) { publishedLocal.set(d.id, !isPublished(d)); updatePublishBtn(); renderBacklog(); renderWeek(); renderStats(); } }
});
document.addEventListener('keydown', e => {
  if (!document.getElementById('modal').classList.contains('open')) return;
  if (e.key === 'Escape') { document.getElementById('modal').classList.remove('open'); currentDraftId = null; }
  else if (e.key === 'ArrowRight') { const d = DRAFTS.find(x => x.id === currentDraftId); if (d && currentSlideIdx < (d.slides||[]).length - 1) { currentSlideIdx++; renderSlide(); } }
  else if (e.key === 'ArrowLeft') { if (currentSlideIdx > 0) { currentSlideIdx--; renderSlide(); } }
});

updateTabCounts();
renderPool();
renderHeader();
renderBacklog();
renderWeek();
renderStats();
</script>
</body>
</html>
'''


def main():
    if len(sys.argv) < 2:
        print("Uso: python3 build_artifact_html.py <output_path>", file=sys.stderr)
        sys.exit(1)
    output_path = sys.argv[1]
    workspace = find_workspace_root()
    news = load_news(workspace)
    drafts = load_drafts(workspace)
    html = build_unified_html(news, drafts, load_brand(workspace))
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"OK: {len(html)} chars -> {output_path} (news={len(news)} keys, drafts={len(drafts)})")


if __name__ == '__main__':
    main()
