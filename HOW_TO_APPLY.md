# Cómo aplicar estos cambios al repo de GitHub

Esta carpeta `repo-updates/` contiene los archivos refactorizados, listos para reemplazar los del repo `Growth4U-systems/linkedin-pipeline`.

## Mapping de archivos

| Archivo en `repo-updates/` | Destino en el repo |
|---|---|
| `BOOTSTRAP_PROMPT.md` | `BOOTSTRAP_PROMPT.md` (sustituir) |
| `README.md` | `README.md` (sustituir) |
| `CHANGELOG.md` | `CHANGELOG.md` (NUEVO) |
| `PLACEHOLDERS.md` | `PLACEHOLDERS.md` (NUEVO) |
| `skills/linkedin-pipeline-curator/SKILL.md` | `skills/linkedin-pipeline-curator/SKILL.md` (sustituir) |
| `skills/linkedin-pipeline-redactor/SKILL.md` | `skills/linkedin-pipeline-redactor/SKILL.md` (sustituir) |
| `scripts/build_artifact_html.py` | `scripts/build_artifact_html.py` (sustituir — patch en `find_workspace_root`) |
| `scripts/publish_due_drafts.py` | `scripts/publish_due_drafts.py` (sustituir — patch en `find_workspace_root`) |
| `scripts/publish_to_metricool.py` | `scripts/publish_to_metricool.py` (NUEVO) |
| `scheduled-tasks/01-daily-linkedin-news-batch.md` | `scheduled-tasks/01-daily-linkedin-news-batch.md` (sustituir — placeholders) |
| `scheduled-tasks/02-publish-due-drafts.md` | `scheduled-tasks/02-publish-due-drafts.md` (sustituir — placeholders) |
| `config/.env.example` | `config/.env.example` (sustituir — añade docs) |

`scripts/draft_to_carousel_html.py` no se ha tocado — el original ya no tenía hardcodes.

**Nota:** hay un archivo `skills/linkedin-pipeline-redactor/SKILL.md.original` que es backup del SKILL viejo (lo dejé como referencia para diff). NO lo subas al repo — solo está en `repo-updates/` para que puedas comparar antes/después si quieres.

## Pasos para hacer commit & push

```bash
# 1. En tu Mac, ve al clone local del repo (o clónalo si no lo tienes)
cd ~/PROYECTOS  # o donde clones repos
git clone git@github.com:Growth4U-systems/linkedin-pipeline.git
cd linkedin-pipeline

# 2. Crea una rama para el refactor
git checkout -b v2-refactor-zero-friction

# 3. Copia los archivos desde repo-updates/ encima de los originales
SRC="/Users/alfonsosb/PROJECTS/Cowork/curso-claude/demo-curso-vacio/PROJECTS/Linkedin Content System/repo-updates"

cp "$SRC/BOOTSTRAP_PROMPT.md" .
cp "$SRC/README.md" .
cp "$SRC/CHANGELOG.md" .
cp "$SRC/PLACEHOLDERS.md" .
cp "$SRC/skills/linkedin-pipeline-curator/SKILL.md" skills/linkedin-pipeline-curator/SKILL.md
cp "$SRC/skills/linkedin-pipeline-redactor/SKILL.md" skills/linkedin-pipeline-redactor/SKILL.md
cp "$SRC/scripts/build_artifact_html.py" scripts/
cp "$SRC/scripts/publish_due_drafts.py" scripts/
cp "$SRC/scripts/publish_to_metricool.py" scripts/
cp "$SRC/scheduled-tasks/01-daily-linkedin-news-batch.md" scheduled-tasks/
cp "$SRC/scheduled-tasks/02-publish-due-drafts.md" scheduled-tasks/
cp "$SRC/config/.env.example" config/

# 4. Verifica los diffs
git status
git diff --stat
git diff BOOTSTRAP_PROMPT.md  # revisa el más importante

# 5. Commit
git add -A
git commit -m "v2: refactor zero-friction install (AskUserQuestion + ABOUT-ME)

- BOOTSTRAP_PROMPT.md reescrito: Step 0 detecta ABOUT-ME, todas las preguntas vía AskUserQuestion
- SKILLs templated: {{USER_NAME}}, {{ANCHOR_CLIENTS}}, {{FOLDER_NAME}} (sin hardcodes)
- Scripts: find_workspace_root() auto-detecta sin nombre fijo (4-step cascade)
- NUEVO scripts/publish_to_metricool.py: módulo bajo nivel con las 5 funciones API
- .env.example: docs detalladas de dónde encontrar cada credencial
- NUEVO PLACEHOLDERS.md: referencia de todos los {{}}
- NUEVO CHANGELOG.md
- Scheduled tasks: placeholders {{}} en lugar de [TODO]"

# 6. Push y abre PR
git push -u origin v2-refactor-zero-friction
gh pr create --title "v2: refactor zero-friction install" --body "Ver CHANGELOG.md"
# o ve a github.com y abre el PR manualmente
```

## Validación post-merge

Una vez mergeado a `main`, prueba la instalación nueva en una sesión Cowork limpia:

```
Setup el LinkedIn pipeline desde https://github.com/Growth4U-systems/linkedin-pipeline.
Lee BOOTSTRAP_PROMPT.md y guíame por la instalación completa preguntándome lo que necesites
vía AskUserQuestion. Quiero el sistema funcionando hoy.
```

Lo que debe pasar:
1. Claude clona el repo
2. **Step 0**: detecta tu `ABOUT-ME/` automáticamente
3. **Step 1**: AskUserQuestion con prerequisitos
4. **Step 3**: AskUserQuestion confirmando los datos auto-detectados
5. **Steps 4-9**: cada paso con AskUserQuestion donde aplique
6. **Step 10**: confirmación final con todos los placeholders sustituidos

Si algún placeholder queda sin sustituir, el bootstrap te lo dice antes del Step 10. Eso es señal de bug — abre issue.

## Si algo va mal

- **El bootstrap no detecta ABOUT-ME**: verifica que la carpeta `ABOUT-ME/` está en el folder padre del pipeline (al mismo nivel que `PROJECTS/`). Adjusta el `find` del Step 0 si la tienes en otro sitio.
- **AskUserQuestion timeout**: ya hay fallback a chat plano en BOOTSTRAP_PROMPT.md, pero abre issue si pasa frecuentemente.
- **Scripts no encuentran la carpeta**: set `LINKEDIN_PIPELINE_FOLDER=...` en el `.env`.
