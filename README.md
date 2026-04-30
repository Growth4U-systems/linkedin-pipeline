# linkedin-pipeline

> Pipeline LinkedIn end-to-end en Cowork: del scraping diario de noticias a la publicación automática en Metricool, con tu voz, tu approval gate, y carruseles PDF generados localmente.

**Tiempo humano por draft:** ~5 minutos.
**Stack:** Cowork (Claude desktop) + Python + Metricool API + Slack DM.
**Coste mensual estimado:** 30-60 EUR (Metricool plan API).

---

## Get started en 1 paso

Abre Cowork, abre un chat nuevo, y pega esto:

```
Setup el LinkedIn pipeline desde https://github.com/Growth4U-systems/linkedin-pipeline.
Lee BOOTSTRAP_PROMPT.md y guíame por la instalación completa preguntándome lo que necesites
(sectores, voz, credenciales, etc) vía AskUserQuestion. Quiero el sistema funcionando hoy.
```

Cowork va a:
1. **Clonar el repo** en `/tmp/linkedin-pipeline/`
2. **Leer `BOOTSTRAP_PROMPT.md`** — el manifiesto de instalación
3. **Detectar tu `ABOUT-ME/`** si lo tienes — autocompleta voz, clientes, empresa
4. **Hacerte 6-8 preguntas** vía `AskUserQuestion` (nunca chat plano) por lo que falte
5. **Personalizar las skills** sustituyendo placeholders con tus datos
6. **Crear los 2 scheduled tasks** (batch diario 7:08am + publisher 8:00am)
7. **Generar el artifact** unificado en Cowork
8. **Pre-aprobar tools** para que las tareas corran sin pedir permiso cada vez

Total: ~30 min. **No editas código. No tocas YAMLs.** Sólo respondes preguntas.

---

## Qué hace este sistema

1. **7:08am · scheduled task** busca 25 noticias frescas en 5 sectores (que tú defines) y propone un ángulo en TU voz por cada una.
2. **Cuando entres en Cowork**, dices `que tenemos hoy`, ves las 25 con sus ángulos.
3. **Eliges 3 números** ("3, 11, 21") y la skill arranca: te lee el artículo, busca posiciones del mercado, te hace 4 preguntas profundas que sacan TU opinión real.
4. **Genera el draft**: post de 800-1500 chars + carrusel 9 slides en tu voz, anclado en TUS clientes.
5. **Lo apruebas en chat** (`aprueba creativo-vs-targeting`) y le asignas fecha y hora.
6. **8:00am del día programado · scheduled task** genera el carrusel PDF, lo programa en Metricool con tu API.
7. **A la hora exacta**, tu post sale en LinkedIn.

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

**Si tienes la carpeta `ABOUT-ME/` en tu proyecto Cowork**, el bootstrap la lee automáticamente:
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

- Cowork (Claude desktop) instalado
- Python 3.10+ con `Pillow`, `playwright`, `requests`
  ```
  pip install playwright pillow requests
  python -m playwright install chromium
  ```
- Metricool plan Advanced o Custom (~25-50 EUR/mes) — ver `config/.env.example` para cómo encontrar las credenciales
- Slack workspace donde puedas auto-DM (opcional pero recomendado)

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
