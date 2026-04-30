# Scheduled task 1 — daily-linkedin-news-batch

## Configuración
- Cron: `8 7 * * *` (cada día 7:08am hora local)
- Notify on completion: sí
- Tools: WebSearch, mcp__workspace__bash, mcp__cowork__update_artifact, slack_send_message

## Cómo crearla en Cowork
1. Sidebar Scheduled Tasks → Create new
2. Pega el prompt de abajo (con todos los `{{}}` ya sustituidos por el bootstrap)
3. taskId: `daily-linkedin-news-batch`
4. cronExpression: `8 7 * * *`

---

## Prompt template (placeholders rellenados por bootstrap)

```
Genera el batch diario de noticias LinkedIn de {{USER_NAME}} ({{COMPANY_NAME}}) y escribe el resultado a disco.

### Flujo
1. WebSearch los 5 sectores en paralelo → 25 noticias frescas (<48h)
2. Genera proposedAngle por noticia en voz {{USER_NAME}}
3. Escribe 6 archivos JSON en OUTPUTS/news/ ({{SECTORS_LIST}}.json + _meta.json)
4. Regenera el artifact unificado vía build_artifact_html.py
5. Push artifact vía mcp__cowork__update_artifact
6. DM Slack al user_id {{SLACK_USER_ID}}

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
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
DIR="$MNT/{{FOLDER_NAME}}/OUTPUTS/news/"

### Tras escribir JSONs, ejecuta builder y push
SCRIPT="$MNT/{{FOLDER_NAME}}/OUTPUTS/_internal/scripts/build_artifact_html.py"
OUT="$MNT/{{FOLDER_NAME}}/OUTPUTS/_internal/built/pipeline.html"
python3 "$SCRIPT" "$OUT"

mcp__cowork__update_artifact con id={{ARTIFACT_ID}} + html_path absoluto + mcp_tools=[]

### DM Slack a {{SLACK_USER_ID}}
Resumen del batch:
- Sectores procesados: {{SECTORS_LIST}}
- Top titular por sector
- Invitación: "que tenemos hoy" para abrir el menú del día.

### Errores
- Si WebSearch no responde: marca el sector como `error: "search timeout"` en su JSON, sigue con los demás.
- Si menos de 3 sectores tienen items frescos: alerta en el DM Slack para que {{USER_NAME}} sepa que el batch es flojo.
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
| `{{SLACK_USER_ID}}` | Resuelto vía slack_search_users con nombre del user |
| `{{ARTIFACT_ID}}` | Default `linkedin-content-pipeline`, configurable |
