# Scheduled task 2 — publish-due-drafts

## Configuración
- Cron: `0 8 * * *` (cada día 8:00am)
- Notify on completion: sí
- Tools: Bash; opcional: slack_send_message

## Cómo se crea (Claude Code o Cowork)
El bootstrap la crea con `mcp__scheduled-tasks__create_scheduled_task`, que existe en las dos apps:
- taskId: `publish-due-drafts`
- cronExpression: `0 8 * * *`
- prompt: el de abajo, con todos los `{{}}` ya sustituidos

Dos modos, que elige el bootstrap en `{{PUBLISH_MODE}}`:
- `metricool`: programa el post en Metricool (de pago, plan con API).
- `manual`: deja el texto y el carrusel en PDF en `OUTPUTS/listos-para-publicar/` y te avisa. Lo publicas tú.

---

## Prompt template (placeholders rellenados por bootstrap)

```
Prepara los drafts LinkedIn aprobados que tocan hoy. Modo: {{PUBLISH_MODE}} (metricool = los programa en Metricool; manual = deja post + carrusel PDF listos para que {{USER_NAME}} los publique).

### Step 1 — Lanzar orquestador
# Carpeta del pipeline (vale en Claude Code y en Cowork)
ROOT="${LINKEDIN_PIPELINE_FOLDER:-{{PIPELINE_ROOT}}}"
if [ ! -d "$ROOT/OUTPUTS" ]; then
  MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
  ROOT="$MNT/{{FOLDER_NAME}}"
fi
[ -d "$ROOT/OUTPUTS" ] || { echo "No encuentro la carpeta del pipeline (OUTPUTS/). Para y avisa al usuario."; exit 1; }
SCRIPT="$ROOT/OUTPUTS/_internal/scripts/publish_due_drafts.py"
LINKEDIN_PUBLISH_MODE={{PUBLISH_MODE}} python3 "$SCRIPT" 2>&1 | tee "${TMPDIR:-/tmp}/publish_run.log"

### Step 2 — Parsear JSON output del script
Campos esperados:
- mode — metricool o manual
- published[] — drafts programados en Metricool (id + metricool_id + hora)
- ready_to_post[] — modo manual: drafts con su .txt y su .pdf listos en OUTPUTS/listos-para-publicar/
- errors[] — errores con razón (Metricool 5xx, playwright crash, etc)
- waiting_approval[] — drafts due hoy pero approved=false (necesitan que el user diga "aprueba")
- skipped — drafts published=true ya (idempotencia)

### Step 3 — Aviso (DM Slack a {{SLACK_USER_ID}} o mensaje final)
Si {{SLACK_USER_ID}} es "none" o no tienes herramienta de Slack, no mandes nada a Slack: el aviso es tu mensaje final de esta ejecución, que la app muestra como notificación.

Formato:

*Publicación LinkedIn · [fecha de hoy]*

[Modo metricool] [N] drafts programados:
- [id] (Metricool [mid]) · [hora programada]

[Modo manual] [N] posts listos para publicar hoy:
- [slug] · [hora] · texto: [ruta .txt] · carrusel: [ruta .pdf]
→ cuando lo publiques, di "publicado [slug]"

[Si waiting_approval] [M] drafts due hoy sin aprobar:
- [id] · [titular] → di "aprueba [slug]" cuando estés listo

[Si errors] [N] errores:
- [id]: [razón]

### Step 4 — Notificación chat (corto)
publish-due-drafts · [N] programados o listos para publicar · [M] errores · [P] pendientes de aprobación

### Errores conocidos
- Falta SCRIPTS/metricool/.env → "credenciales Metricool faltan"
- Falta playwright → "ejecuta `python -m playwright install chromium` en tu terminal local"
- Metricool 401/403 → credenciales inválidas, no retries (avisa al user para regenerar token)
- Metricool 5xx → drafts quedan para mañana (idempotencia: el script no marca published=true si la API falla)
```

---

## Placeholders que el bootstrap rellena

| Placeholder | Origen |
|---|---|
| `{{FOLDER_NAME}}` | Nombre del folder elegido en Step 1 |
| `{{PIPELINE_ROOT}}` | Ruta absoluta de la carpeta del pipeline |
| `{{PUBLISH_MODE}}` | `manual` o `metricool` |
| `{{USER_NAME}}` | Nombre del usuario |
| `{{SLACK_USER_ID}}` | Resuelto vía slack_search_users con nombre del user, o `none` |
