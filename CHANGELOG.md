# CHANGELOG

## v3.0.0 — 2026-12-08 · Claude Code o Cowork, y publicación sin Metricool

El pipeline ya no depende de Cowork. Se instala con el mismo prompt en Claude Code (app de escritorio o terminal) y en Cowork.

### Changed

- **`BOOTSTRAP_PROMPT.md`**: el Step 0 detecta el entorno (`/sessions/*/mnt` = Cowork; si no, Claude Code con la carpeta de trabajo). En Claude Code las skills se instalan en `.claude/skills/` y el panel es un HTML que se abre en el navegador; en Cowork sigue el `.skill` y el artifact. Lee también la ficha del `CLAUDE.md` si no hay `ABOUT-ME/`.
- **Skills y tareas programadas**: resuelven la carpeta con `LINKEDIN_PIPELINE_FOLDER`, luego `{{PIPELINE_ROOT}}` (ruta absoluta que pone el bootstrap) y, si no existe, `/sessions/*/mnt/{{FOLDER_NAME}}`. Subir el artifact y avisar por Slack pasan a ser opcionales.
- **Metricool opcional**: `publish_due_drafts.py` tiene modo `manual` (`--manual` o `LINKEDIN_PUBLISH_MODE=manual`), que deja el texto y el carrusel PDF en `OUTPUTS/listos-para-publicar/`. Sin credenciales de Metricool pasa solo a modo manual. El bootstrap pregunta el modo en el Step 1.
- **Slack opcional**: `SLACK_USER_ID=none` avisa en la propia app.
- **Firma propia**: el carrusel y el panel leen `TEMPLATES/brand.json` (`brand`, `handle`, `name`, `role`), que escribe el bootstrap. Antes llevaban fijo «@alfonso · Growth Systems».
- **Órdenes cortas en el redactor**: «aprueba [slug] [día hora]» y «publicado [slug]» actualizan el draft sin pasar por el flujo de redacción.
- El bootstrap instala `pillow`, `playwright` y `requests` (el carrusel PDF los necesita también en modo manual) y valida Metricool con `--test-credentials`.

### Removed

- `skills/*.skill`: zips viejos con rutas de un ordenador concreto. El bootstrap los genera en la instalación desde las carpetas de `skills/`.
- `HOW_TO_APPLY.md`: instrucciones de una sola vez para aplicar la v2.

### Fixed

- `publish_due_drafts.py` llamaba a `schedule_post()` con argumentos que no coincidían con su firma: la publicación en Metricool fallaba siempre. Ahora usa `schedule_post(text, pdf_b64, publication_dt, config)` y la zona horaria de `METRICOOL_TIMEZONE`.
- `draft_to_carousel_html.py` buscaba el logo en dos rutas fijas de un ordenador concreto. Ahora lo busca en `TEMPLATES/` de la carpeta del pipeline.
- El redactor tenía fija la ruta del artifact de un ordenador concreto.
- Con `LINKEDIN_PUBLISH_MODE=metricool` y sin credenciales, la tarea de las 8:00 fallaba cada día. Ahora pasa a manual.
- Un draft ya preparado (`readyToPost`) no se vuelve a procesar, en ningún modo; un draft sin texto da error en vez de un `.txt` vacío.

### Conocido

- El panel (`build_artifact_html.py`) trae fijos los 5 sectores por defecto: con sectores propios, las noticias se guardan y el chat las lista, pero el panel no las pinta.

## v2.0.0 — 2026-04-30 · Refactor cero-fricción

Refactor completo basado en feedback de instalación real. Objetivo: que un usuario nuevo del repo no tenga que tocar nada hardcodeado. Todo se rellena en runtime desde `ABOUT-ME/` o desde `AskUserQuestion`.

### Breaking changes

- **SKILLs ya no contienen el nombre de Alfonso ni sus clientes.** Ahora son templates con `{{USER_NAME}}`, `{{ANCHOR_CLIENTS}}`, etc. El bootstrap los rellena durante la instalación.
- **Scripts ya no buscan la carpeta "Posts de Linkedin" hardcodeada.** Auto-detectan vía:
  1. ENV var `LINKEDIN_PIPELINE_FOLDER`
  2. Path relativo desde el script (`OUTPUTS/_internal/scripts/`)
  3. cwd o ancestros con `OUTPUTS/`
  4. Fallback en mounts
- **Scheduled tasks ya no tienen `[TODO]`.** Se usan `{{}}` resueltos por el bootstrap.

### Added

- `scripts/publish_to_metricool.py` — módulo nuevo con las 5 funciones que el orquestador (`publish_due_drafts.py`) importa:
  - `load_env()`, `html_carousel_to_pngs()`, `pngs_to_carousel_pdf()`, `encode_pdf_base64()`, `schedule_post()`
  - Incluye `--list-profiles` y `--test-credentials` para debug standalone
  - Header con instrucciones detalladas de cómo encontrar las 3 credenciales Metricool
- `PLACEHOLDERS.md` — referencia completa de todos los `{{}}` con su origen y cómo se rellenan
- `CHANGELOG.md` — este archivo
- `BOOTSTRAP_PROMPT.md` reescrito:
  - **Step 0 nuevo** — detección de `ABOUT-ME/` antes de Step 1
  - **Reglas duras** explícitas: toda pregunta vía `AskUserQuestion`, nunca chat plano
  - **Cero hardcode** — instrucciones para sustituir `{{}}` con datos del usuario
  - **Sección "Si algo falla"** ampliada con casos reales (AskUserQuestion timeout, playwright missing, Metricool 4xx/5xx)

### Changed

- `config/.env.example` — instrucciones detalladas de cómo encontrar cada credencial Metricool, paso a paso (URL del dashboard, ubicación del token, etc.). Añade `LINKEDIN_PIPELINE_FOLDER` como ENV var opcional para override de auto-detección.
- `README.md` — sección "Personalización: placeholders + ABOUT-ME" nueva. Estructura del repo actualizada.
- `skills/linkedin-pipeline-curator/SKILL.md` — `Posts de Linkedin` → `{{FOLDER_NAME}}`, `Alfonso` → `{{USER_NAME}}`, sectores con emoji genérico vía `userContext.sectors`.
- `skills/linkedin-pipeline-redactor/SKILL.md` — todos los Bnext/Monzo/etc. → `{{ANCHOR_CLIENT_*}}`. Sección "Voz de Alfonso" → `{{USER_BIO}}` con bloque explicativo de origen.
- `scripts/build_artifact_html.py` y `publish_due_drafts.py` — `find_workspace_root()` reescrita con cascada de detección.

### Migration guide (de v1 a v2)

Si tienes una instalación v1 funcionando:

1. **Backup** tu carpeta entera del pipeline.
2. **Re-clona** el repo y ejecuta el bootstrap nuevo. Te detectará `ABOUT-ME/` (si lo tienes) y autocompletará. Si no, tarda 5 min más en preguntas.
3. **Restaura** tus drafts: copia `OUTPUTS/drafts/*.json` desde el backup. Los drafts son agnósticos al refactor.
4. **NO copies** `OUTPUTS/_internal/skills-source/` desde el backup — son los SKILLs viejos sin templating. Deja los nuevos.

Si el bootstrap detecta SKILLs viejos (con `Alfonso` hardcoded), te avisa y los re-genera desde el repo.

---

## v1.0.0 — 2026-04 · Initial release

Pipeline LinkedIn end-to-end con scheduled tasks, skills curator + redactor, publisher a Metricool. Personalizado de Alfonso (Growth4U) por defecto.
