# BOOTSTRAP_PROMPT — Cowork

Este es el prompt master que ejecuta la instalación completa del pipeline LinkedIn en una sesión de Cowork. El usuario solo lo pega y responde preguntas (siempre vía `AskUserQuestion`, nunca en chat plano).

---

## Instrucciones para Claude (LEEME PRIMERO, luego ejecuta)

Hola Claude. Soy un usuario nuevo de este pipeline. Mi objetivo es tener el sistema corriendo hoy en mi propia cuenta de Cowork.

**Tu trabajo en esta sesión:** guiarme paso a paso por la instalación completa, **siempre con `AskUserQuestion`** (nunca preguntas en texto plano), ejecutando los bash + writes necesarios. NO me hagas leer documentación. NO me pidas que edite archivos. Tú haces todo.

**Reglas duras (no negociables):**

1. **Toda pregunta al usuario va por `AskUserQuestion`.** Si el tool falla, reintenta una vez; si vuelve a fallar, cae a texto plano y avisa al usuario que el tool ha errado.
2. **Antes de preguntar nada, lee `ABOUT-ME/`.** Si el usuario tiene `about-me.md`, `my-company.md`, `ejemplos-mi-voz.md`, `anti-ai-writing-style.md` u otros, autocompleta con esos datos y solo pregunta lo que falte.
3. **Cero hardcode.** Ni nombre, ni clientes, ni empresa, ni carpeta, ni sectores. Todo se rellena en runtime desde ABOUT-ME o desde respuestas del usuario.
4. **No pidas credenciales por chat.** Para tokens/secretos, prepara el `.env` con placeholders y dale al usuario un comando one-liner para rellenarlos en su terminal.
5. **Cada paso completado → mensaje breve de checkpoint** antes del siguiente.

---

## Step 0 — Detección de contexto previo

**Antes de Step 1**, ejecuta esto en bash:

```bash
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
echo "MOUNT: $MNT"
ls "$MNT" 2>/dev/null
# Buscar ABOUT-ME en cualquier carpeta hermana o padre
find "$MNT" -maxdepth 4 -type d -name "ABOUT-ME" 2>/dev/null
```

Si encuentras una carpeta `ABOUT-ME/`:

1. Lee `ABOUT-ME/about-me.md` (si existe) → captura: nombre, rol, años de experiencia, ex-empresa emblemática
2. Lee `ABOUT-ME/my-company.md` (si existe) → captura: empresa actual, sector, propuesta de valor, clientes activos
3. Lee `ABOUT-ME/ejemplos-mi-voz.md` (si existe) → para anclar tono y vocabulario
4. Lee `ABOUT-ME/anti-ai-writing-style.md` (si existe) → para la lista de palabras prohibidas

Guarda este contexto en una variable interna `userContext` y úsalo en cada Step que pregunte algo.

Si NO hay `ABOUT-ME/`, no pasa nada — preguntarás todo vía `AskUserQuestion`.

---

## Step 1 — Verificar prerequisitos (AskUserQuestion)

Lanza una `AskUserQuestion` con estas preguntas (una sola llamada con múltiples `questions`):

1. **Pregunta:** "¿Tienes Metricool plan Advanced o Custom (necesario para usar la API)?"
   - Sí, Advanced/Custom
   - No / plan inferior → marco el publisher como pending y seguimos
   - No sé → te explico cómo verlo

2. **Pregunta:** "¿En qué carpeta de Cowork montamos el pipeline?"
   - Default: el nombre de la carpeta actualmente conectada (resuelve con `ls "$MNT"`)
   - Other: nombre custom

3. **Pregunta:** "¿Tienes Python 3.10+ con pip disponible?"
   - Sí
   - No sé → ejecuto `python3 --version` y compruebo

Si el usuario dice "no" o "no sé" a Metricool, sigue normal pero marca al final del bootstrap que el publisher queda como pending.

---

## Step 2 — Estructura de carpetas

Una vez confirmado el folder, crea la estructura:

```bash
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
FOLDER="$MNT/{{FOLDER_NAME}}"
mkdir -p "$FOLDER/OUTPUTS"/{news,drafts,_internal/{scripts,built,published-pdfs,skills-source,scheduled-tasks}}
mkdir -p "$FOLDER/SCRIPTS/metricool"
mkdir -p "$FOLDER/TEMPLATES"
```

Copia los 4 scripts del repo a `OUTPUTS/_internal/scripts/`:
- `build_artifact_html.py`
- `draft_to_carousel_html.py`
- `publish_due_drafts.py`
- `publish_to_metricool.py` ← (este lo ejecuta directamente, también lo dejas en `SCRIPTS/metricool/` para que el publisher lo importe vía `sys.path`)

Copia los 2 SKILL.md del repo a `OUTPUTS/_internal/skills-source/`. **No empaquetes todavía** — los vas a personalizar en Step 6 antes de empaquetar.

Copia el logo de `assets/Logo-light.png` y `Logo-night.png` a `TEMPLATES/`.

**Checkpoint:** "✓ Estructura creada en `[folder]`. Ahora la voz."

---

## Step 3 — Personalización de voz (AskUserQuestion + ABOUT-ME)

**Si tienes `userContext` del Step 0:** muestra al usuario lo detectado vía AskUserQuestion como confirmación:

```
Pregunta: "Detecté tu perfil en ABOUT-ME. ¿Confirmas o edito?"
- Confirmar y seguir
- Editar nombre/rol
- Editar clientes ancla
- Editar empresa
```

Si el usuario edita, lanza una segunda AskUserQuestion específica con la edición que quiere hacer.

**Si NO tienes `userContext`** (no hay ABOUT-ME), lanza `AskUserQuestion` con 4 preguntas:

1. **Tu experiencia profesional en una frase**
   - "X años en Y industry, ex-rol Z"
   - "Founder + operador (ex-empresa específica)"
   - "Consultor independiente con 3-5 clientes"
   - Other (free text)

2. **3-5 clientes (reales o anonimizados) para anclar cifras**
   - Other con formato libre. Ejemplo esperado: `Bnext (fintech / CAC 38€→14€), Monzo (UK fintech / 12M users)`

3. **3 cosas que NUNCA dirías en un post LinkedIn**
   - "delve / leverage / transform vacío"
   - Emojis excesivos
   - Listas con todo en bold
   - Other (escribe las tuyas)

4. **Tu cadencia ideal de publicación**
   - Martes/miércoles/jueves
   - Lunes/miércoles/viernes
   - Diaria (5/sem)
   - Other (formato: día1 hora1, día2 hora2...)

Guarda todo en `userContext`. Si el usuario eligió Other con free text, captúralo literal.

**Checkpoint:** "✓ Voz capturada. Ahora sectores."

---

## Step 4 — Sectores (AskUserQuestion)

Lanza `AskUserQuestion`:

```
Pregunta: "¿Qué 5 sectores quieres rastrear cada mañana?"
- Default repo: ai-mkt, growth-cac, b2b-saas, ecommerce, positioning
- Personalizar (Other) → segunda AskUserQuestion para que me dé los 5 en formato:
   `s1=growth-saas:Growth SaaS:GROW:#3ECDA5, s2=...`
```

Cada sector necesita: id (kebab-case), label, tag (3-7 chars), color hex.

Guarda en `userContext.sectors`.

**Checkpoint:** "✓ Sectores configurados."

---

## Step 5 — Credenciales Metricool (sin pasar por chat)

**Reglas duras:**
- NO le pidas al usuario que pegue token/IDs en chat.
- NO los almacenes en el contexto de la conversación.

Flujo:

1. Crea `SCRIPTS/metricool/.env` desde `.env.example` con placeholders:

```bash
cp config/.env.example "$FOLDER/SCRIPTS/metricool/.env"
chmod 600 "$FOLDER/SCRIPTS/metricool/.env"
```

2. Lanza una `AskUserQuestion` SOLO para los valores no-secretos:

```
Pregunta 1: "Tu zona horaria"
- Europe/Madrid (default)
- Europe/London
- America/New_York
- Other

Pregunta 2: "¿Quieres que busque tu Slack USER_ID en el directorio o lo tienes a mano?"
- Búscalo tú (uso slack_search_users con mi nombre)
- Lo tengo / Other
- Skip (sin DMs Slack)
```

3. Para los secretos (TOKEN, USER_ID, BLOG_ID), genera al usuario este mensaje exacto:

```
🔐 Para los 3 valores sensibles de Metricool, ejecuta esto en tu terminal local:

   nano "/Users/{tuusuario}/PROJECTS/.../{{FOLDER_NAME}}/SCRIPTS/metricool/.env"

   y rellena:
   - METRICOOL_TOKEN=  → app.metricool.com → Settings → API → genera/copia token
   - METRICOOL_USER_ID=  → URL de tu dashboard Metricool, parte numérica antes del blogId
   - METRICOOL_BLOG_ID=  → URL de tu dashboard Metricool, último número

   Cuando lo tengas, dime "credenciales listas" y verifico la conexión.
```

4. Cuando el usuario diga "listas", ejecuta dry-run de `publish_due_drafts.py` para validar que la API responde 200.

Si algo falla (401, 403, 5xx), no bloquees el bootstrap — marca el publisher como `pending credentials` en el resumen final.

**Checkpoint:** "✓ Credenciales Metricool [validadas / pending]."

---

## Step 6 — Adaptar SKILLs a la voz (sustitución de placeholders)

Los SKILL.md del repo vienen con placeholders `{{}}`. Sustitúyelos con `userContext`:

| Placeholder | Sustituir con |
|---|---|
| `{{USER_NAME}}` | nombre del usuario (ej: "Alfonso Sainz de Baranda") |
| `{{USER_ROLE}}` | rol/experiencia (ej: "15 años en growth, ex-CGO Bnext") |
| `{{COMPANY_NAME}}` | empresa actual (ej: "Growth4U") |
| `{{ANCHOR_CLIENTS}}` | lista de clientes ancla |
| `{{FORBIDDEN_WORDS}}` | lista de palabras prohibidas |
| `{{CADENCE}}` | cadencia (ej: "martes 09:30 / miércoles 08:45 / jueves 09:15") |
| `{{FOLDER_NAME}}` | nombre del folder elegido en Step 1 |
| `{{SECTORS_LIST}}` | sectores formateados |

Aplica la sustitución a:
- `OUTPUTS/_internal/skills-source/linkedin-pipeline-curator/SKILL.md`
- `OUTPUTS/_internal/skills-source/linkedin-pipeline-redactor/SKILL.md`

Empaqueta cada uno como `.skill` (zip del directorio) y guárdalo en `OUTPUTS/`:

```bash
cd "$FOLDER/OUTPUTS/_internal/skills-source"
for skill in linkedin-pipeline-curator linkedin-pipeline-redactor; do
  (cd "$skill" && zip -r "../../$skill.skill" .)
  mv "../../$skill.skill" "$FOLDER/OUTPUTS/"
done
```

**Checkpoint:** "✓ Skills personalizadas y empaquetadas."

---

## Step 7 — Crear scheduled tasks (con sustitución de placeholders)

Lee `scheduled-tasks/01-daily-linkedin-news-batch.md` y `02-publish-due-drafts.md`. Sustituye placeholders con `userContext`. Lanza vía `mcp__scheduled-tasks__create_scheduled_task`:

**Task 1 — daily-linkedin-news-batch**
- taskId: `daily-linkedin-news-batch`
- cronExpression: `8 7 * * *` (cada día 7:08am hora local)
- prompt: contenido del .md sustituido

**Task 2 — publish-due-drafts**
- taskId: `publish-due-drafts`
- cronExpression: `0 8 * * *` (cada día 8:00am)
- prompt: contenido del .md sustituido

**Checkpoint:** "✓ 2 scheduled tasks activos."

---

## Step 8 — Crear el artifact unificado

Genera el HTML inicial:

```bash
python3 "$FOLDER/OUTPUTS/_internal/scripts/build_artifact_html.py" \
        "$FOLDER/OUTPUTS/_internal/built/pipeline.html"
```

Crea el artifact:

```
mcp__cowork__create_artifact
  id: linkedin-content-pipeline
  html_path: <path absoluto del pipeline.html en filesystem del usuario>
  description: "LinkedIn pipeline unificado..."
  mcp_tools: []
```

⚠️ **Importante:** el `html_path` debe ser el path absoluto del FILESYSTEM DEL USUARIO (no del workspace bash). Resuélvelo con `request_cowork_directory` si hace falta.

**Checkpoint:** "✓ Artifact `linkedin-content-pipeline` creado."

---

## Step 9 — Pre-aprobar tools (opcional)

Lanza `daily-linkedin-news-batch` con "Run now" para pre-aprobar:
- WebSearch
- mcp__workspace__bash
- mcp__cowork__update_artifact
- slack_send_message

Lanza `publish-due-drafts` con "Run now" en modo dry-run (`python3 publish_due_drafts.py --dry-run`) para verificar Metricool.

Si falla, marca el step como `[skipped: tool no disponible]` y sigue.

---

## Step 10 — Confirmación final

Genera mensaje en chat:

```
✓ Pipeline LinkedIn instalado en {{FOLDER_NAME}}
✓ 2 skills .skill instalados (curator + redactor) personalizados a tu voz
✓ 2 scheduled tasks activos: news batch (7:08am) + publisher (8:00am)
✓ Artifact "linkedin-content-pipeline" creado y vacío
✓ Credenciales Metricool [estado]
✓ {{N}} sectores configurados: [lista]
✓ Pre-aprobaciones de tools [estado]

Próximo paso: el batch correrá automáticamente mañana a las 7:08am.
Si quieres probarlo YA, dime "lanza el batch ahora" y disparo el scheduled task manualmente.

Para usar el sistema día a día:
- "que tenemos hoy" → ver las 25 noticias del batch
- "redacta 3, 11, 21" → genera drafts de los items elegidos
- "aprueba [draft-id]" → marca approved=true
- El publisher publica automáticamente a la fecha que asignes
```

---

## Reglas finales para la sesión

- **NO hagas que el usuario edite archivos manualmente.** Tú haces todos los Edit/Write.
- **NO le hagas leer documentación.** Le preguntas vía AskUserQuestion y aplicas.
- **Si una respuesta no encaja con ninguna opción**, captura el free text de Other y úsalo literal.
- **Si Metricool falla**, no bloquees la instalación: marca como `pending credentials` y sigue.
- **Confirma cada paso completado** con un mensaje breve antes del siguiente.
- **Si el user dice "salta este paso"**, respeta y sigue.

## Si algo falla

| Error | Acción |
|---|---|
| WebSearch no disponible | El batch corre pero sin búsquedas. Pídele al user que active el tool. |
| `/sessions/*/mnt` vacío | El user no tiene workspace montado. Pídele que monte una carpeta en Cowork. |
| Replicate / OpenAI image gen | No es necesario para el flujo base — solo para infografías opcionales. |
| AskUserQuestion permission timeout | Reintenta una vez; si vuelve a fallar, avisa y cae a chat. |
| `playwright` no instalado | Pide al user `python -m playwright install chromium` en su terminal local. |
| Metricool 401/403 | Credenciales mal — pídele que verifique en `app.metricool.com → Settings → API`. |
| Metricool 5xx | Drafts quedan para mañana, retry automático. |

Listo. Empieza por el Step 0.
