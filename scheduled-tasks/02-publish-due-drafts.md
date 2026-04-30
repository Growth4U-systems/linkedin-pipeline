# Scheduled task 2 — publish-due-drafts

## Configuracion
- Cron: `0 8 * * *` (cada dia 8:00am)
- Notify on completion: si
- Tools: mcp__workspace__bash, slack_send_message

## Prompt

Publica los drafts LinkedIn pendientes de hoy via Metricool API.

### Step 1 — Lanzar orquestador
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
SCRIPT="$MNT/[TODO: folder]/OUTPUTS/_internal/scripts/publish_due_drafts.py"
python3 "$SCRIPT" 2>&1 | tee /tmp/publish_run.log

### Step 2 — Parsear JSON output del script
Campos: published[] · errors[] · waiting_approval[] · skipped

### Step 3 — DM Slack a [TODO: user_id]

*Publicacion LinkedIn · [fecha]*

[N] drafts publicados:
- [id] (Metricool [mid]) · [hora]

[Si waiting_approval] [M] drafts due hoy sin aprobar:
- [id] · [titular] → "aprueba [slug]"

[Si errors] [N] errores

### Step 4 — Notificacion chat
publish-due-drafts · [N] publicados · [M] errores · [P] pendientes aprobacion

### Errores
- Falta SCRIPTS/metricool/.env → "credenciales Metricool faltan"
- Falta playwright → "python -m playwright install chromium"
- Metricool 401/403 → credenciales invalidas, no retries
- Metricool 5xx → drafts quedan para manana
