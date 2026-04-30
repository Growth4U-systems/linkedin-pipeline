# Scheduled task 1 — daily-linkedin-news-batch

## Configuracion
- Cron: `8 7 * * *` (cada dia 7:08am hora local)
- Notify on completion: si
- Tools: WebSearch, mcp__workspace__bash, mcp__cowork__update_artifact, slack_send_message

## Como crearla en Cowork
1. Sidebar Scheduled Tasks → Create new
2. Pega el prompt de abajo
3. taskId: daily-linkedin-news-batch
4. cronExpression: 8 7 * * *

## Prompt (personaliza valores [TODO])

Genera el batch diario de noticias LinkedIn de [TODO: nombre] ([TODO: empresa]) y escribe el resultado a disco.

### Flujo
1. WebSearch 5 sectores en paralelo → 25 noticias frescas (<48h)
2. Genera proposedAngle por noticia en voz [TODO: nombre]
3. Escribe 6 archivos JSON en OUTPUTS/news/
4. Regenera el artifact unificado via build_artifact_html.py
5. Push artifact via mcp__cowork__update_artifact
6. DM Slack al user_id [TODO: tu user_id]

### Sectores (PERSONALIZA segun tus verticales)
ai-mkt / growth-cac / b2b-saas / ecommerce / positioning

### Voz del usuario
[TODO: pega aqui descripcion de tu voz: experiencia profesional, clientes para anclar cifras, anti-AI-writing rules, tono]

### Plantillas proposedAngle
- dato_cifra → "Confirmo + matiz: [cifra]. En [cliente] [evidencia]"
- hot_take → "Hot take / Contra-take: [posicion]. En [cliente] [evidencia]"
- launch → "Aprendizaje aplicable: [que cambia]. En [cliente] [paralelo]"
- framework → "Adopto / Adapto: [version propia]"
- caso → "Aprendizaje sectorial: [leccion]"
- tendencia → "Confirmo / Contradigo: [posicion vs estudio]"
- plataforma → "Confirmo + accion urgente: [accion]"

NUNCA inventes cifras. Si no tienes dato, marca "[verifica cifra]".

### Path de escritura
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
DIR="$MNT/[TODO: nombre folder]/OUTPUTS/news/"

### Tras escribir JSONs, ejecuta builder y push
SCRIPT="$MNT/[TODO]/OUTPUTS/_internal/scripts/build_artifact_html.py"
OUT="$MNT/[TODO]/OUTPUTS/_internal/built/pipeline.html"
python3 "$SCRIPT" "$OUT"

mcp__cowork__update_artifact con id linkedin-content-pipeline + html_path absoluto + mcp_tools []

### DM Slack a [TODO: tu user_id]
Resumen del batch con sectores + top titular + invitacion a "que tenemos hoy"
