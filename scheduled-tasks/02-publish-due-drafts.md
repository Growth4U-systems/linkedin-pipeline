# Scheduled task 2 — publish-due-drafts

## Configuración
- Cron: `0 8 * * *` (cada día 8:00am)
- Notify on completion: sí
- Tools: mcp__workspace__bash, slack_send_message

## Cómo crearla en Cowork
1. Sidebar Scheduled Tasks → Create new
2. Pega el prompt de abajo (con todos los `{{}}` ya sustituidos por el bootstrap)
3. taskId: `publish-due-drafts`
4. cronExpression: `0 8 * * *`

---

## Prompt template (placeholders rellenados por bootstrap)

```
Publica los drafts LinkedIn pendientes de hoy vía Metricool API.

### Step 1 — Lanzar orquestador
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
SCRIPT="$MNT/{{FOLDER_NAME}}/OUTPUTS/_internal/scripts/publish_due_drafts.py"
python3 "$SCRIPT" 2>&1 | tee /tmp/publish_run.log

### Step 2 — Parsear JSON output del script
Campos esperados:
- published[] — drafts publicados con éxito (id + metricool_id + hora)
- errors[] — errores con razón (Metricool 5xx, playwright crash, etc)
- waiting_approval[] — drafts due hoy pero approved=false (necesitan que el user diga "aprueba")
- skipped — drafts published=true ya (idempotencia)

### Step 3 — DM Slack a {{SLACK_USER_ID}}

Formato:

*Publicación LinkedIn · [fecha de hoy]*

[N] drafts publicados:
- [id] (Metricool [mid]) · [hora programada]

[Si waiting_approval] [M] drafts due hoy sin aprobar:
- [id] · [titular] → di "aprueba [slug]" cuando estés listo

[Si errors] [N] errores:
- [id]: [razón]

### Step 4 — Notificación chat (corto)
publish-due-drafts · [N] publicados · [M] errores · [P] pendientes de aprobación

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
| `{{SLACK_USER_ID}}` | Resuelto vía slack_search_users con nombre del user |
