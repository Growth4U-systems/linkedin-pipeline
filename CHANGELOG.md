# CHANGELOG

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
