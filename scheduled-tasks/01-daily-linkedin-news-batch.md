# Scheduled task 1 — daily-linkedin-news-batch

## Configuración
- Cron: `8 7 * * *` (cada día 7:08am hora local)
- Notify on completion: sí
- Tools: WebSearch, Bash; opcionales: mcp__cowork__update_artifact (solo Cowork), slack_send_message

## Cómo se crea (Claude Code o Cowork)
El bootstrap la crea con `mcp__scheduled-tasks__create_scheduled_task`, que existe en las dos apps:
- taskId: `daily-linkedin-news-batch`
- cronExpression: `8 7 * * *`
- prompt: el de abajo, con todos los `{{}}` ya sustituidos

A mano: en la barra lateral, Tareas programadas → Nueva, y pega el prompt.

Ojo: una tarea programada corre con la app abierta y el ordenador despierto. Si a las 7:08 está cerrado, corre al abrirla.

---

## Prompt template (placeholders rellenados por bootstrap)

```
Genera el batch diario de noticias LinkedIn de {{USER_NAME}} ({{COMPANY_NAME}}) y escribe el resultado a disco.

### Flujo
1. WebSearch los 5 sectores en paralelo → 25 noticias frescas (<48h)
2. Genera proposedAngle por noticia en voz {{USER_NAME}}
3. Escribe 6 archivos JSON en OUTPUTS/news/ ({{SECTORS_LIST}}.json + _meta.json)
4. Regenera el panel vía build_artifact_html.py (y en Cowork, súbelo al artifact)
5. Avisa: DM de Slack a {{SLACK_USER_ID}} o, sin Slack, en tu mensaje final

### Sectores a rastrear
{{SECTORS_DETAILED}}

(El bootstrap rellena este bloque con los 5 sectores configurados — id, label, tag, color.)

### Voz del usuario
{{USER_BIO}}

Anti-AI-writing rules: {{FORBIDDEN_WORDS}}

### Plantillas proposedAngle por tipo
- dato_cifra → "Confirmo + matiz: [cifra]. En [cliente] [evidencia]"
- hot_take → "Hot take / Contra-take: [posición]. En [cliente] [evidencia]"
- launch → "Aprendizaje aplicable: [qué cambia]. En [cliente] [paralelo]"
- framework → "Adopto / Adapto: [versión propia]"
- caso → "Aprendizaje sectorial: [lección]"
- tendencia → "Confirmo / Contradigo: [posición vs estudio]"
- plataforma → "Confirmo + acción urgente: [acción]"

NUNCA inventes cifras. Si no tienes dato, marca "[verifica cifra]". Los clientes ancla disponibles para cifras reales son: {{ANCHOR_CLIENTS}}.

### Path de escritura
# Carpeta del pipeline (vale en Claude Code y en Cowork)
ROOT="${LINKEDIN_PIPELINE_FOLDER:-{{PIPELINE_ROOT}}}"
if [ ! -d "$ROOT/OUTPUTS" ]; then
  MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
  ROOT="$MNT/{{FOLDER_NAME}}"
fi
[ -d "$ROOT/OUTPUTS" ] || { echo "No encuentro la carpeta del pipeline (OUTPUTS/). Para y avisa al usuario."; exit 1; }
DIR="$ROOT/OUTPUTS/news/"

### Tras escribir JSONs, regenera el panel
SCRIPT="$ROOT/OUTPUTS/_internal/scripts/build_artifact_html.py"
OUT="$ROOT/OUTPUTS/_internal/built/pipeline.html"
python3 "$SCRIPT" "$OUT"

Si tienes la herramienta `mcp__cowork__update_artifact` (Cowork), sube el panel: id={{ARTIFACT_ID}}, html_path = ruta absoluta de "$OUT", mcp_tools=[]. Si no la tienes (Claude Code), no hagas nada más: el panel es ese fichero y se abre en el navegador.

### Aviso a {{USER_NAME}} (DM Slack a {{SLACK_USER_ID}} o mensaje final)
Si {{SLACK_USER_ID}} es "none" o no tienes herramienta de Slack, no mandes nada a Slack: el aviso es tu mensaje final de esta ejecución, que la app muestra como notificación.
Resumen del batch:
- Sectores procesados: {{SECTORS_LIST}}
- Top titular por sector
- Invitación: "que tenemos hoy" para abrir el menú del día.

### Errores
- Si WebSearch no responde: marca el sector como `error: "search timeout"` en su JSON, sigue con los demás.
- Si menos de 3 sectores tienen items frescos: dilo en el aviso para que {{USER_NAME}} sepa que el batch es flojo.
```

---

## Placeholders que el bootstrap rellena

| Placeholder | Origen |
|---|---|
| `{{USER_NAME}}` | ABOUT-ME/about-me.md o AskUserQuestion |
| `{{COMPANY_NAME}}` | ABOUT-ME/my-company.md o AskUserQuestion |
| `{{USER_BIO}}` | Bio compuesta a partir de los archivos ABOUT-ME |
| `{{ANCHOR_CLIENTS}}` | Lista de clientes ancla del usuario |
| `{{FORBIDDEN_WORDS}}` | ABOUT-ME/anti-ai-writing-style.md o AskUserQuestion |
| `{{SECTORS_LIST}}` | IDs separados por coma (ej: `ai-mkt,growth-cac,...`) |
| `{{SECTORS_DETAILED}}` | Lista detallada por sector con label/tag/color |
| `{{FOLDER_NAME}}` | Nombre del folder elegido en Step 1 |
| `{{PIPELINE_ROOT}}` | Ruta absoluta de la carpeta del pipeline |
| `{{SLACK_USER_ID}}` | Resuelto vía slack_search_users con nombre del user, o `none` |
| `{{ARTIFACT_ID}}` | Default `linkedin-content-pipeline`, configurable |
