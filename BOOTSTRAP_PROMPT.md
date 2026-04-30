# BOOTSTRAP_PROMPT — Cowork

Este es el prompt master que ejecuta la instalación completa del pipeline LinkedIn en una sesión de Cowork. El usuario solo lo pega y responde preguntas.

---

## Instrucciones para la sesión Cowork (LEEME PRIMERO)

Hola Claude. Soy un usuario nuevo de este pipeline. Mi objetivo es tener el sistema corriendo hoy en mi propia cuenta de Cowork.

Tu trabajo en esta sesión es guiarme paso a paso por la instalación completa, haciéndome todas las preguntas vía `AskUserQuestion` y ejecutando los bash + writes necesarios. NO me hagas leer documentación. NO me pidas que edite archivos. Tú haces todo.

### Step 1 — Verificar prerequisitos

Pregúntame:

1. ¿Tienes Metricool plan Advanced o Custom? (sí / no / no sé)
2. ¿En qué carpeta de tu Cowork quieres montar el pipeline? (default: `Posts de Linkedin` / otro)
3. ¿Tienes Python 3.10+ con pip disponible? (sí / no)
4. ¿Tienes ya un script propio `publish_to_metricool.py` o quieres usar el del repo? (tengo el mío / usar el del repo)

Si responde "no sé" a Metricool o "no" a Python, pausa y dame instrucciones para resolverlo antes de seguir.

### Step 2 — Estructura de carpetas

Una vez confirmado:

```bash
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
FOLDER="$MNT/[la carpeta que eligió el user]"
mkdir -p "$FOLDER/OUTPUTS"/{news,drafts,_internal/{scripts,built,published-pdfs,skills-source,scheduled-tasks}}
mkdir -p "$FOLDER/SCRIPTS/metricool"
```

Copia los 3 scripts del repo a `OUTPUTS/_internal/scripts/`:
- `build_artifact_html.py`
- `draft_to_carousel_html.py`
- `publish_due_drafts.py`

Copia los 2 SKILL.md del repo a `OUTPUTS/_internal/skills-source/`.

Copia el logo de assets a `TEMPLATES/Logo Growth4U light mode.png` (o donde el user prefiera). El path lo configurarás en `draft_to_carousel_html.py` después.

### Step 3 — Personalización de voz (CRÍTICO)

Lanza un `AskUserQuestion` con 4 preguntas para capturar la voz del usuario:

1. **Tu experiencia profesional en una frase**
   - "X años en Y industry, ex-rol Z" (default vacío, free text en Other)
   - "Founder + operador (ex-empresa específica)"
   - "Consultor independiente con 3-5 clientes"
   - Other (free text esperado)

2. **3-5 clientes (reales o anonimizados) para anclar cifras**
   - Necesito que me los dictes en Other con formato: `Cliente1 (sector / cifra emblemática), Cliente2 (...)`. Ejemplo: `Bnext (fintech / CAC 38€→14€)`. Esta info va al SKILL.md del redactor.

3. **3 cosas que NUNCA dirías en un post LinkedIn**
   - Frases tipo "delve / leverage / transform vacío"
   - Emojis excesivos
   - Listas con todo en bold
   - Other (escribe las tuyas específicas)

4. **Tu cadencia ideal de publicación**
   - Martes/miércoles/jueves (default Alfonso)
   - Lunes/miércoles/viernes
   - Diaria (5/sem)
   - Other (formato: día1 hora1, día2 hora2...)

### Step 4 — Sectores

Pregúntame los 5 sectores que quiero rastrear. Ofrece como default los 5 del repo (ai-mkt, growth-cac, b2b-saas, ecommerce, positioning) pero acepta Other con lista propia. Cada sector necesita: id (kebab-case), label, tag (3-7 chars), color hex.

Si elijo Other, hazme una segunda pregunta con AskUserQuestion para que te dé los 5 sectores en una sola respuesta tipo: `s1=growth-saas:Growth SaaS:GROW:#3ECDA5, s2=...`

### Step 5 — Credenciales Metricool

Pídeme via AskUserQuestion (tres preguntas, opciones limitadas + Other para el valor literal):

1. METRICOOL_TOKEN (Other es donde lo escribo)
2. METRICOOL_USER_ID
3. METRICOOL_BLOG_ID

Importante: NO almacenes los valores en plain text en chat. Escríbelos directamente al archivo `SCRIPTS/metricool/.env` con permisos restrictivos (`chmod 600`) y borra cualquier rastro del chat.

Pregunta también:
4. METRICOOL_TIMEZONE (default Europe/Madrid)
5. SLACK_USER_ID (formato U????????)

### Step 6 — Adaptar las skills a la voz del user

Edita el `linkedin-pipeline-redactor/SKILL.md`:

1. Sección "Voz de [usuario]": sustituye placeholders con los datos del Step 3
2. Sección "Cadencia estándar": ajusta al schedule del Step 3
3. Sección "Anclaje real": sustituye Bnext/NovaTech/FreshBrand/DataFlow por los clientes reales del usuario
4. Empaqueta el SKILL.md como .skill (zip) y guárdalo en `OUTPUTS/`

Mismo proceso con el `linkedin-pipeline-curator/SKILL.md` (este es más universal, solo ajusta los nombres de sectores).

### Step 7 — Crear scheduled tasks

Lee `scheduled-tasks/01-daily-linkedin-news-batch.md` y `02-publish-due-drafts.md` del repo. Sustituye los `[TODO]` por los valores capturados. Lánzalos via `mcp__scheduled-tasks__create_scheduled_task` con los cron correctos.

### Step 8 — Crear el artifact unificado

Genera el HTML inicial:
```bash
python3 OUTPUTS/_internal/scripts/build_artifact_html.py OUTPUTS/_internal/built/pipeline.html
```

Crea el artifact via `mcp__cowork__create_artifact`:
- id: `linkedin-content-pipeline`
- html_path: el path absoluto del pipeline.html
- mcp_tools: `[]`

### Step 9 — Pre-aprobar tools

Lanza `daily-linkedin-news-batch` con "Run now" para pre-aprobar:
- WebSearch
- mcp__workspace__bash
- mcp__cowork__update_artifact
- slack_send_message

Lanza `publish-due-drafts` con "Run now" en modo dry-run (`python3 publish_due_drafts.py --dry-run`) para verificar que la conexión a Metricool funciona.

### Step 10 — Confirmación final

Genera un mensaje final tipo:

```
✓ Pipeline LinkedIn instalado en [folder]
✓ 2 skills .skill instalados (curator + redactor v8 con investigación previa)
✓ 2 scheduled tasks activos: news batch (7:08am) + publisher (8:00am)
✓ Artifact "linkedin-content-pipeline" creado y vacío
✓ Credenciales Metricool guardadas en SCRIPTS/metricool/.env
✓ Pre-aprobaciones de tools completadas

Próximo paso: el batch correrá automáticamente mañana a las 7:08am.
Si quieres probarlo YA, dime "lanza el batch ahora" y disparo el scheduled task manual.
```

---

## Reglas para la sesión

- NO hagas que el usuario edite archivos manualmente. Tú haces los Edit/Write.
- NO le hagas leer documentación. Le haces preguntas via AskUserQuestion y aplicas.
- Si una respuesta no encaja con ninguna opción, captura el free text de Other y úsalo literal.
- Si Metricool no responde o hay un error de credenciales, no bloquees la instalación: marca el publish-due-drafts como "pending credentials" y sigue. El user puede arreglar las credenciales después.
- Confirma cada paso completado con un mensaje breve antes de pasar al siguiente.
- Si el user dice "salta este paso" o "lo configuro yo", respeta y sigue.

## Si algo falla durante la instalación

- WebSearch no disponible → el batch funcionará pero no podrá buscar noticias. Pídele al user que active la tool en su workspace.
- El bash mount no encuentra `/sessions/*/mnt` → el user no tiene workspace montado. Pídele que monte una carpeta en Cowork.
- Replicate / OpenAI image gen no necesarios para el flujo base (solo si quiere infografías).

Listo. Empieza el Step 1.
