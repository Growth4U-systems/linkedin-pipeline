# linkedin-pipeline

> Pipeline LinkedIn end-to-end para **Claude Code o Cowork**: del rastreo diario de noticias al post listo para publicar, con tu voz, tu aprobación antes de cada post y carruseles PDF generados en local. La publicación automática en Metricool es opcional.

**Tiempo humano por draft:** ~5 minutos.
**Stack:** Claude Code o Cowork (app de escritorio de Claude) + Python. Opcionales: Metricool API para publicar solo, Slack para los avisos.
**Coste mensual:** 0 € extra si publicas tú. 30-60 € si quieres publicación automática (Metricool plan API).

---

## Get started en 1 paso

Abre tu carpeta de trabajo en **Claude Code** (o una carpeta conectada en **Cowork**), abre un chat nuevo y pega esto:

```
Instala el pipeline de LinkedIn desde https://github.com/Growth4U-systems/linkedin-pipeline.
Lee BOOTSTRAP_PROMPT.md y guíame por la instalación preguntándome lo que necesites
(sectores, voz, cómo quiero publicar) con AskUserQuestion. Quiero el sistema funcionando hoy.
```

Claude va a:
1. **Detectar dónde estás** (Claude Code o Cowork) y adaptar rutas, skills y panel
2. **Descargar el repo** en un directorio temporal y leer `BOOTSTRAP_PROMPT.md`
3. **Leer tu ficha** (`ABOUT-ME/` o tu `CLAUDE.md`) si la tienes: voz, clientes, empresa
4. **Hacerte 6-8 preguntas** vía `AskUserQuestion` por lo que falte, entre ellas si publicas tú o con Metricool
5. **Personalizar e instalar las skills** (en Code, en `.claude/skills/` de tu carpeta)
6. **Crear las 2 tareas programadas** (noticias 7:08 + publicación 8:00)
7. **Generar el panel** (artifact en Cowork; fichero HTML en Code)
8. **Lanzar una prueba** para que apruebes los permisos una vez

Total: ~30 min. **No editas código. No tocas YAMLs.** Sólo respondes preguntas.

---

## Qué hace este sistema

1. **7:08am · scheduled task** busca 25 noticias frescas en 5 sectores (que tú defines) y propone un ángulo en TU voz por cada una.
2. **Cuando entres en Cowork**, dices `que tenemos hoy`, ves las 25 con sus ángulos.
3. **Eliges 3 números** ("3, 11, 21") y la skill arranca: te lee el artículo, busca posiciones del mercado, te hace 4 preguntas profundas que sacan TU opinión real.
4. **Genera el draft**: post de 800-1500 chars + carrusel 9 slides en tu voz, anclado en TUS clientes.
5. **Lo apruebas en chat** (`aprueba creativo-vs-targeting`) y le asignas fecha y hora.
6. **8:00am del día programado · scheduled task** genera el carrusel PDF y:
   - **modo manual** (por defecto): te deja el texto y el PDF en `OUTPUTS/listos-para-publicar/` y te avisa. Lo subes tú y dices `publicado creativo-vs-targeting`.
   - **modo Metricool**: lo programa con tu API y a la hora exacta sale en LinkedIn.

Las tareas programadas corren con la app abierta y el ordenador despierto. Si está cerrado a la hora, corren al abrirla.

---

## Estructura del repo

```
.
├── README.md                          ← este archivo
├── BOOTSTRAP_PROMPT.md                ← manifiesto de instalación con AskUserQuestion + ABOUT-ME
├── CHANGELOG.md                       ← historial de versiones
├── PLACEHOLDERS.md                    ← referencia de todos los {{}} y de dónde vienen
├── LICENSE
├── skills/
│   ├── linkedin-pipeline-curator/SKILL.md      ← templated con {{FOLDER_NAME}}
│   └── linkedin-pipeline-redactor/SKILL.md     ← templated con {{USER_NAME}}, {{ANCHOR_CLIENTS}}...
├── scripts/
│   ├── build_artifact_html.py         ← regenera el HTML del artifact (auto-detecta carpeta)
│   ├── draft_to_carousel_html.py      ← convierte JSON draft a HTML 9-slides
│   ├── publish_due_drafts.py          ← orquestador: drafts due → carousel → Metricool
│   └── publish_to_metricool.py        ← módulo de bajo nivel con las 5 funciones API
├── scheduled-tasks/
│   ├── 01-daily-linkedin-news-batch.md     ← templated con {{USER_NAME}}, {{SECTORS_*}}...
│   └── 02-publish-due-drafts.md            ← templated
├── config/
│   └── .env.example                   ← con instrucciones detalladas de cómo encontrar cada valor
├── sample-data/
│   ├── news/
│   └── drafts/
└── assets/
    ├── Logo-light.png
    ├── Logo-night.png
    └── infographic.png
```

---

## Personalización: placeholders + ABOUT-ME

El sistema NO tiene nada hardcodeado. Todo se rellena en runtime.

**Si tienes la carpeta `ABOUT-ME/` (o tu ficha en el `CLAUDE.md`)**, el bootstrap la lee automáticamente:
- `about-me.md` → `{{USER_NAME}}`, `{{USER_ROLE}}`, `{{USER_BIO}}`
- `my-company.md` → `{{COMPANY_NAME}}`, `{{ANCHOR_CLIENTS_CURRENT}}`
- `ejemplos-mi-voz.md` → tono, ejemplos de redacción
- `anti-ai-writing-style.md` → `{{FORBIDDEN_WORDS}}`

**Si no tienes ABOUT-ME**, el bootstrap te pregunta vía `AskUserQuestion` (nunca chat plano) por:
- Voz, experiencia profesional, ex-empresa emblemática
- 3-5 clientes ancla (con cifras reales o anonimizadas)
- 5 sectores a rastrear
- Cadencia ideal de publicación
- Palabras prohibidas (anti-AI-writing rules)

Ver `PLACEHOLDERS.md` para la referencia completa.

---

## Requirements

- Claude Code (app de escritorio o terminal) o Cowork
- Python 3.10+ con `Pillow`, `playwright`, `requests`
  ```
  pip install playwright pillow requests
  python -m playwright install chromium
  ```
- Opcional: Metricool plan Advanced o Custom (~25-50 EUR/mes) para publicar solo. Ver `config/.env.example`
- Opcional: Slack, si quieres los avisos por DM

---

## Roadmap

- [ ] Variantes de voz (multi-cliente / multi-marca)
- [ ] Soporte para Buffer / Hootsuite como alternativas a Metricool
- [ ] Generación automática de cover image con Replicate
- [ ] Integración con Notion para roadmap editorial
- [ ] Modo "ABOUT-ME-first" más profundo (lectura de ejemplos de voz para fine-tunear el tone)

---

## Licencia

MIT. Usa, modifica, comparte.

Pipeline original diseñado por [Alfonso Sainz de Baranda](https://www.linkedin.com/in/alfonsosainzdebaranda/) (Growth4U) en colaboración con Claude. Refactorizado v2 para soportar instalación cero-fricción con AskUserQuestion + ABOUT-ME auto-detection.
