# PLACEHOLDERS — Referencia completa

Todos los `{{}}` que aparecen en SKILLs, scheduled tasks y BOOTSTRAP_PROMPT, con su origen y cómo se rellenan.

El bootstrap (en `BOOTSTRAP_PROMPT.md`) sigue una cascada para cada placeholder:

1. **Lee `ABOUT-ME/`** del folder padre del pipeline. Si encuentra el dato, lo usa.
2. **Si no**, pregunta al usuario vía `AskUserQuestion` (nunca chat plano).
3. **Si el usuario elige "Other"**, captura el free text literal.

---

## Placeholders del usuario

| Placeholder | Tipo | Origen recomendado | Ejemplo |
|---|---|---|---|
| `{{USER_NAME}}` | string | `ABOUT-ME/about-me.md` → `name:` | "Alfonso Sainz de Baranda" |
| `{{USER_ROLE}}` | string | ABOUT-ME → `role:` | "15 años en growth, ex-CGO Bnext" |
| `{{USER_BIO}}` | párrafo | Compuesto desde about-me + my-company | "[N años en X], ex-rol Y. Ha trabajado con A, B, C. Hoy CEO de Z con 3 clientes activos: ..." |
| `{{COMPANY_NAME}}` | string | `ABOUT-ME/my-company.md` → `name:` | "Growth4U" |
| `{{FORBIDDEN_WORDS}}` | lista | `ABOUT-ME/anti-ai-writing-style.md` o pregunta | "delve, leverage, transform vacío, emojis excesivos, listas con bold" |

## Placeholders de clientes

| Placeholder | Tipo | Uso | Ejemplo |
|---|---|---|---|
| `{{ANCHOR_CLIENTS}}` | lista | Lista plana de todos los clientes ancla | "Bnext, Monzo, Bit2Me, GoCardless, NovaTech, FreshBrand, DataFlow" |
| `{{ANCHOR_CLIENTS_HISTORICAL}}` | lista | Solo clientes pasados (ex-roles, exits) | "Monzo, Bit2Me, GoCardless" |
| `{{ANCHOR_CLIENTS_CURRENT}}` | lista | Clientes activos actuales | "NovaTech, FreshBrand, DataFlow" |
| `{{ANCHOR_CLIENT_PRIMARY}}` | string | Cliente emblemático para ejemplos en preguntas | "Bnext" |
| `{{ANCHOR_CLIENT_HISTORICAL}}` | string | Un cliente pasado para "ejemplo de evidencia 2022" | "Bnext" |
| `{{ANCHOR_CLIENT_CURRENT}}` | string | Un cliente actual para "ahora mismo" | "NovaTech" |

## Placeholders del folder

| Placeholder | Tipo | Uso | Ejemplo |
|---|---|---|---|
| `{{FOLDER_NAME}}` | string | Nombre del folder donde vive el pipeline | "Linkedin Content System" |
| `{{ARTIFACT_ID}}` | slug | ID del artifact unificado en Cowork | "linkedin-content-pipeline" |
| `{{PIPELINE_ROOT}}` | ruta | Ruta absoluta de la carpeta del pipeline. En Claude Code es fija; en Cowork cambia por sesión y las skills caen a `/sessions/*/mnt/{{FOLDER_NAME}}` | "/Users/ana/Trabajo/linkedin-pipeline" |
| `{{PUBLISH_MODE}}` | enum | `manual` (publicas tú) o `metricool` | "manual" |

## Placeholders de sectores

| Placeholder | Tipo | Uso | Ejemplo |
|---|---|---|---|
| `{{SECTORS_LIST}}` | csv | IDs de sectores, separados por coma | "ai-mkt,growth-cac,b2b-saas,ecommerce,positioning" |
| `{{SECTORS_DETAILED}}` | bloque | Tabla detallada por sector | id/label/tag/color por línea |
| `{{SECTOR_N_EMOJI}}` | emoji | Emoji asociado al color del sector N | "🟣", "🔵", "🟢", "🟠" |
| `{{SECTOR_N_LABEL}}` | string | Label visible del sector N | "AI + Marketing" |

## Placeholders de cadencia

| Placeholder | Tipo | Uso | Ejemplo |
|---|---|---|---|
| `{{CADENCE}}` | string | Cadencia completa | "martes 09:30 / miércoles 08:45 / jueves 09:15" |
| `{{CADENCE_PRIMARY}}` | string | Slot principal para ejemplos | "martes 09:30" |

## Placeholders de Slack/Metricool

| Placeholder | Tipo | Uso | Ejemplo |
|---|---|---|---|
| `{{SLACK_USER_ID}}` | string | User ID Slack para auto-DM, o `none` para avisar en la app | "U0123ABCDEF" |

(Las credenciales Metricool — TOKEN, USER_ID, BLOG_ID — viven en `.env`, no en placeholders. Ver `config/.env.example`.)

---

## Cómo el bootstrap rellena cada placeholder

### Step 0 (detección de contexto)

```bash
MNT=$(ls -d /sessions/*/mnt 2>/dev/null | head -1)
BASE="${MNT:-$(pwd)}"   # Cowork: la carpeta montada · Claude Code: la carpeta de trabajo
ABOUT=$(find "$BASE" -maxdepth 4 -type d -name "ABOUT-ME" 2>/dev/null | head -1)
```

Si `$ABOUT` existe, lee:
- `about-me.md` → extrae `name`, `role`, etc. (busca patrones tipo `name: X` o headers `## Profesional`)
- `my-company.md` → extrae `company_name`, `clients[]`
- `anti-ai-writing-style.md` → captura la lista entera como `FORBIDDEN_WORDS`

### Step 3 (voz) — Si ABOUT-ME existe:

```
AskUserQuestion: "Detecté tu perfil:
  USER_NAME=Alfonso, COMPANY=Growth4U, CLIENTS=Bnext, Monzo, ...
  ¿Confirmas o edito?"
```

### Step 3 (voz) — Si ABOUT-ME no existe:

`AskUserQuestion` con 4 preguntas (nombre+rol, clientes, palabras prohibidas, cadencia).

### Step 4 (sectores)

`AskUserQuestion` "los 5 default o personalizar?".

### Step 5 (Slack)

```
AskUserQuestion: "¿Busco tu Slack USER_ID o lo tienes a mano?"
```

Si "búscalo tú": `mcp__slack_search_users(query="<USER_NAME>")` → toma el `id`.

### Step 6 (sustitución)

Aplica todas las sustituciones a:
- `OUTPUTS/_internal/skills-source/linkedin-pipeline-curator/SKILL.md`
- `OUTPUTS/_internal/skills-source/linkedin-pipeline-redactor/SKILL.md`
- Prompts de los 2 scheduled tasks (antes de `mcp__scheduled-tasks__create_scheduled_task`)

Con un script de Python (`str.replace`), no con `sed -i`: en macOS `sed -i` necesita `''` y un `&` o un `|` en un nombre o una ruta rompe la sustitución.

---

## Validación post-bootstrap

Tras ejecutar todo, el bootstrap valida que NO quedan placeholders sin sustituir:

```bash
FOLDER="{{PIPELINE_ROOT}}"
RESIDUAL=$(grep -rE "\{\{[A-Z_]+\}\}" "$FOLDER/OUTPUTS/_internal/" 2>/dev/null)
if [ -n "$RESIDUAL" ]; then
  echo "⚠️  Placeholders residuales (revisa):"
  echo "$RESIDUAL"
fi
```

Si encuentra placeholders sin rellenar, los reporta al usuario antes del Step 10 (confirmación final).
