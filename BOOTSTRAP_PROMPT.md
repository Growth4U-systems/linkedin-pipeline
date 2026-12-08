# BOOTSTRAP_PROMPT — Claude Code o Cowork

Este es el prompt master que ejecuta la instalación completa del pipeline LinkedIn en una sesión de **Claude Code** (app de escritorio o terminal) o de **Cowork**. Funciona igual en las dos: el Step 0 detecta dónde estás. El usuario solo lo pega y responde preguntas (siempre vía `AskUserQuestion`, nunca en chat plano).

---

## Instrucciones para Claude (LEEME PRIMERO, luego ejecuta)

Hola Claude. Soy un usuario nuevo de este pipeline. Mi objetivo es tener el sistema corriendo hoy en mi propia cuenta, en la app desde la que te hablo (Claude Code o Cowork).

**Tu trabajo en esta sesión:** clonar o descargar este repo (en un directorio temporal, nunca dentro de mi carpeta) y guiarme paso a paso por la instalación completa, **siempre con `AskUserQuestion`** (nunca preguntas en texto plano), ejecutando los bash + writes necesarios. NO me hagas leer documentación. NO me pidas que edite archivos. Tú haces todo.

**Reglas duras (no negociables):**

1. **Toda pregunta al usuario va por `AskUserQuestion`.** Si el tool falla, reintenta una vez; si vuelve a fallar, cae a texto plano y avisa al usuario que el tool ha errado.
2. **Antes de preguntar nada, lee `ABOUT-ME/`.** Si el usuario tiene `about-me.md`, `my-company.md`, `ejemplos-mi-voz.md`, `anti-ai-writing-style.md` u otros, autocompleta con esos datos y solo pregunta lo que falte.
3. **Cero hardcode.** Ni nombre, ni clientes, ni empresa, ni carpeta, ni sectores. Todo se rellena en runtime desde ABOUT-ME o desde respuestas del usuario.
4. **No pidas credenciales por chat.** Para tokens/secretos, prepara el `.env` con placeholders y dale al usuario un comando one-liner para rellenarlos en su terminal.
5. **Cada paso completado → mensaje breve de checkpoint** antes del siguiente.

---

## Step 0 — Dónde estás y contexto previo

**Antes de Step 1**, ejecuta esto en bash:

```bash
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
if [ -n "$MNT" ]; then
  echo "ENTORNO: cowork"; BASE="$MNT"; ls "$MNT"
else
  echo "ENTORNO: code"; BASE="$(pwd)"; echo "CARPETA: $BASE"
fi
# Buscar ABOUT-ME (o tu ficha) cerca de la carpeta de trabajo
find "$BASE" -maxdepth 4 -type d -name "ABOUT-ME" 2>/dev/null
```

Guarda `ENTORNO` (`code` o `cowork`). Cambia cuatro cosas en el resto de pasos:

| | Claude Code | Cowork |
|---|---|---|
| Carpeta del pipeline (`ROOT`) | la carpeta de trabajo actual, o una subcarpeta que elija el usuario | `$MNT/<carpeta montada>` |
| Skills | se copian a `.claude/skills/<nombre>/SKILL.md` de la carpeta que abres en Code | se empaquetan como `.skill` y el usuario las instala |
| Panel | fichero HTML que se abre en el navegador | artifact de Cowork |
| Rutinas | `mcp__scheduled-tasks__create_scheduled_task` | igual |

Si no hay `ABOUT-ME/`, busca la ficha en otros nombres habituales: `ficha-negocio.md` y `estilo.md` (los del curso Claude Agentic), o un `CLAUDE.md` con su ficha (quién es, a quién vende, su tono, sus clientes). Si el `CLAUDE.md` apunta a otro fichero, léelo también. Cualquiera de ellos cuenta como ABOUT-ME, en Claude Code y en Cowork.

```bash
find "$BASE" -maxdepth 4 \( -name "ficha-negocio.md" -o -name "estilo.md" -o -name "CLAUDE.md" \) -not -path "*/node_modules/*" 2>/dev/null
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

1. **Pregunta:** "¿Cómo quieres publicar?"
   - Lo publico yo (recomendado para empezar) → `PUBLISH_MODE=manual`: cada mañana te dejo el texto y el carrusel en PDF listos para subir. Sin coste extra.
   - Automático con Metricool → `PUBLISH_MODE=metricool`. Necesita plan Advanced o Custom (API, de pago).
   - No sé → te explico la diferencia

2. **Pregunta:** "¿En qué carpeta montamos el pipeline?"
   - En Claude Code: Default = una subcarpeta `linkedin-pipeline/` dentro de la carpeta actual. Other: otra ruta.
   - En Cowork: Default = la carpeta actualmente conectada (resuelve con `ls "$MNT"`). Other: nombre custom.

3. **Pregunta:** "¿Tienes Python 3.10+ con pip disponible?"
   - Sí
   - No sé → ejecuto `python3 --version` y compruebo

Si elige Metricool pero luego no tiene credenciales, el publisher pasa solo a modo manual: no bloquea nada.

---

## Step 2 — Estructura de carpetas

Una vez confirmado el folder, crea la estructura:

```bash
# Cowork: FOLDER="$MNT/{{FOLDER_NAME}}"   ·   Claude Code: FOLDER="<ruta absoluta elegida en Step 1>"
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

Copia el logo de `assets/Logo-light.png` y `Logo-night.png` a `TEMPLATES/` (si el usuario tiene su propio logo, cópialo como `TEMPLATES/Logo-light.png`).

Instala lo que necesita el carrusel PDF (también en modo manual). Si `pip` o la descarga fallan, dale los comandos para su terminal y sigue:

```bash
python3 -m pip install --user pillow playwright requests
python3 -m playwright install chromium
```

Tras el Step 3 (voz), escribe la firma del carrusel y del panel en `TEMPLATES/brand.json`: `{"brand": "<empresa del usuario>", "handle": "<su @ o su nombre>", "name": "<nombre y apellido>", "role": "<cargo>"}`.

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

## Step 5 — Credenciales Metricool (solo si `PUBLISH_MODE=metricool`; si no, salta al Step 6)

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
- Sin Slack (recomendado si no lo usas) → `SLACK_USER_ID=none`: te aviso en la propia app

(Esta pregunta va también en modo manual: hazla aunque te saltes el resto del Step 5.)
```

3. Para los secretos (TOKEN, USER_ID, BLOG_ID), genera al usuario este mensaje exacto:

```
🔐 Para los 3 valores sensibles de Metricool, ejecuta esto en tu terminal local:

   nano "<ruta absoluta de $FOLDER>/SCRIPTS/metricool/.env"

   y rellena:
   - METRICOOL_TOKEN=  → app.metricool.com → Settings → API → genera/copia token
   - METRICOOL_USER_ID=  → URL de tu dashboard Metricool, parte numérica antes del blogId
   - METRICOOL_BLOG_ID=  → URL de tu dashboard Metricool, último número

   Cuando lo tengas, dime "credenciales listas" y verifico la conexión.
```

4. Cuando el usuario diga "listas", valida la conexión con `python3 "$FOLDER/SCRIPTS/metricool/publish_to_metricool.py" --test-credentials` (llama a la API; el `--dry-run` del publisher no la llama).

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
| `{{PIPELINE_ROOT}}` | ruta absoluta de la carpeta del pipeline (en Cowork, la de esta sesión: si cambia, las skills caen solas a `/sessions/*/mnt`) |
| `{{PUBLISH_MODE}}` | `manual` o `metricool` (Step 1) |
| `{{SLACK_USER_ID}}` | ID de Slack o `none` |
| `{{ARTIFACT_ID}}` | `linkedin-content-pipeline` |
| `{{SECTORS_LIST}}` | sectores formateados |

Aplica la sustitución a:
- `OUTPUTS/_internal/skills-source/linkedin-pipeline-curator/SKILL.md`
- `OUTPUTS/_internal/skills-source/linkedin-pipeline-redactor/SKILL.md`

**Instalar las skills según `ENTORNO`:**

- **Claude Code:** cópialas a la carpeta de skills del proyecto, donde Claude Code las encuentra solo:

```bash
WORK="$(pwd)"   # la carpeta que abre el usuario en Claude Code (no la subcarpeta del pipeline)
mkdir -p "$WORK/.claude/skills"
cp -R "$FOLDER/OUTPUTS/_internal/skills-source/linkedin-pipeline-curator" "$WORK/.claude/skills/"
cp -R "$FOLDER/OUTPUTS/_internal/skills-source/linkedin-pipeline-redactor" "$WORK/.claude/skills/"
```

  Pide permiso para escribir en `.claude` si la app lo pregunta. Las skills se cargan al abrir una sesión nueva en esa carpeta.

- **Cowork:** empaqueta cada uno como `.skill` (zip del directorio) y guárdalo en `OUTPUTS/` para que el usuario lo instale:

```bash
cd "$FOLDER/OUTPUTS/_internal/skills-source"
for skill in linkedin-pipeline-curator linkedin-pipeline-redactor; do
  (cd "$skill" && zip -r "../../$skill.skill" .)
  mv "../../$skill.skill" "$FOLDER/OUTPUTS/"
done
```

**Checkpoint:** "✓ Skills personalizadas e instaladas."

---

## Step 7 — Crear scheduled tasks (con sustitución de placeholders)

Lee `scheduled-tasks/01-daily-linkedin-news-batch.md` y `02-publish-due-drafts.md`. Sustituye placeholders con `userContext` (incluidos `{{PIPELINE_ROOT}}`, `{{PUBLISH_MODE}}` y `{{SLACK_USER_ID}}`). Lanza vía `mcp__scheduled-tasks__create_scheduled_task`, que existe en Claude Code y en Cowork. Si no está disponible, dale al usuario los dos prompts listos para pegar en Tareas programadas → Nueva.

Avisa al usuario: las rutinas corren con la app abierta y el ordenador despierto; si está cerrado a la hora, corren al abrirla.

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

## Step 8 — Crear el panel

Genera el HTML inicial (en las dos apps):

```bash
python3 "$FOLDER/OUTPUTS/_internal/scripts/build_artifact_html.py" \
        "$FOLDER/OUTPUTS/_internal/built/pipeline.html"
```

**Solo en Cowork**, crea el artifact. **En Claude Code** no hay artifact: dile al usuario la ruta de `pipeline.html` para abrirlo en el navegador, y sigue.

```
mcp__cowork__create_artifact
  id: linkedin-content-pipeline
  html_path: <path absoluto del pipeline.html en filesystem del usuario>
  description: "LinkedIn pipeline unificado..."
  mcp_tools: []
```

⚠️ **Importante:** el `html_path` debe ser el path absoluto del FILESYSTEM DEL USUARIO (no del workspace bash). Resuélvelo con `request_cowork_directory` si hace falta.

**Checkpoint:** "✓ Panel listo: [artifact de Cowork creado | abre <ruta>/pipeline.html en el navegador]."

---

## Step 9 — Pre-aprobar tools (opcional)

Lanza `daily-linkedin-news-batch` con "Run now" para que el usuario apruebe una vez los permisos que va a necesitar cada mañana (búsqueda web, Bash y, si aplica, el artifact de Cowork y Slack).

Lanza `publish-due-drafts` con "Run now" en modo dry-run (`python3 publish_due_drafts.py --dry-run`) para verificar que el carrusel se genera (y, en modo metricool, la API).

Si falla, marca el step como `[skipped: tool no disponible]` y sigue.

---

## Step 10 — Confirmación final

Genera mensaje en chat:

```
✓ Pipeline LinkedIn instalado en {{FOLDER_NAME}} ({{ENTORNO}})
✓ 2 skills instaladas (curator + redactor) personalizadas a tu voz
✓ 2 tareas programadas: noticias (7:08) + publicación (8:00)
✓ Panel: [artifact de Cowork | ruta de pipeline.html para abrir en el navegador]
✓ Publicación: [manual: te dejo post + PDF en OUTPUTS/listos-para-publicar/ | Metricool: credenciales estado]
✓ {{N}} sectores configurados: [lista]
✓ Pre-aprobaciones de tools [estado]

Próximo paso: el batch correrá automáticamente mañana a las 7:08am.
Si quieres probarlo YA, dime "lanza el batch ahora" y disparo el scheduled task manualmente.

Para usar el sistema día a día:
- "que tenemos hoy" → ver las 25 noticias del batch
- "redacta 3, 11, 21" → genera drafts de los items elegidos
- "aprueba [draft-id]" → marca approved=true
- Modo Metricool: se publica solo a la fecha que asignes
- Modo manual: esa mañana te dejo el texto y el PDF; cuando lo subas, di "publicado [slug]"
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
| `/sessions/*/mnt` vacío | Normal en Claude Code: usa la carpeta de trabajo. En Cowork, pídele que monte una carpeta. |
| `mcp__scheduled-tasks__create_scheduled_task` no existe | Dale los dos prompts para pegar en Tareas programadas → Nueva. |
| `mcp__cowork__create_artifact` no existe | Estás en Claude Code: el panel es `pipeline.html`, sin artifact. |
| Replicate / OpenAI image gen | No es necesario para el flujo base — solo para infografías opcionales. |
| AskUserQuestion permission timeout | Reintenta una vez; si vuelve a fallar, avisa y cae a chat. |
| `playwright` no instalado | Pide al user `python -m playwright install chromium` en su terminal local. |
| Metricool 401/403 | Credenciales mal — pídele que verifique en `app.metricool.com → Settings → API`. |
| Metricool 5xx | Drafts quedan para mañana, retry automático. |

Listo. Empieza por el Step 0.
