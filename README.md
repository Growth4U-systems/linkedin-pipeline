# linkedin-pipeline

> Pipeline LinkedIn end-to-end en Cowork: del scraping diario de noticias a la publicacion automatica en Metricool, con tu voz, tu approval gate, y carruseles PDF generados localmente.

**Tiempo humano por draft:** ~5 minutos.
**Stack:** Cowork (Claude desktop) + Python + Metricool API + Slack DM.
**Coste mensual estimado:** 30-60 EUR (Metricool plan API + uso ocasional de Replicate para imagenes).

---

## Get started en 1 paso

Abre Cowork, abre un chat nuevo, y pega esto:

```
Setup el LinkedIn pipeline desde https://github.com/Growth4U-systems/linkedin-pipeline.
Lee BOOTSTRAP_PROMPT.md y guiame por la instalacion completa preguntandome lo que necesites
(sectores, voz, credenciales, etc). Quiero el sistema funcionando hoy.
```

Cowork va a clonar el repo, leer las instrucciones, hacerte 8-10 preguntas via AskUserQuestion,
y dejarte el sistema corriendo en ~30 min. No editas codigo. No tocas YAMLs. Solo respondes preguntas.

---

## Que hace este sistema

1. **7:08am · scheduled task** busca 25 noticias frescas en 5 sectores (que tu defines) y propone un angulo en TU voz por cada una.
2. **Cuando entres en Cowork**, dices `que tenemos hoy`, ves las 25 con sus angulos.
3. **Eliges 3 numeros** ("3, 11, 21") y la skill arranca: te lee el articulo, busca posiciones del mercado, te hace 4 preguntas profundas que sacan TU opinion real.
4. **Genera el draft**: post de 800-1500 chars + carrusel 9 slides en tu voz, anclado en TUS clientes.
5. **Lo apruebas en chat** (`aprueba creativo-vs-targeting`) y le asignas fecha y hora.
6. **8:00am del dia programado · scheduled task** genera el carrusel PDF, lo programa en Metricool con tu API.
7. **A la hora exacta**, tu post sale en LinkedIn.

[Ver infografia del flujo completo](./assets/infographic.png)

---

## Estructura del repo

```
.
├── README.md                          ← este archivo
├── BOOTSTRAP_PROMPT.md                ← prompt master para Cowork
├── INSTALL.md                         ← guia detallada (manual fallback)
├── LICENSE
├── skills/
│   ├── linkedin-pipeline-curator/SKILL.md
│   └── linkedin-pipeline-redactor/SKILL.md
├── scripts/
│   ├── build_artifact_html.py
│   ├── draft_to_carousel_html.py
│   └── publish_due_drafts.py
├── scheduled-tasks/
│   ├── 01-daily-linkedin-news-batch.md
│   └── 02-publish-due-drafts.md
├── config/
│   └── .env.example
├── sample-data/
│   ├── news/
│   └── drafts/
└── assets/
    ├── Logo-light.png
    ├── Logo-night.png
    └── infographic.png
```

---

## Personalizacion (lo que el bootstrap te preguntara)

| Pieza | Que tienes que aportar |
|---|---|
| **Voz** | Tu experiencia profesional, clientes para anclar cifras reales, tu lista de palabras prohibidas |
| **Sectores** | 5 verticales de tu nicho (default: ai-mkt, growth-cac, b2b-saas, ecommerce, positioning) |
| **Cadencia** | Default martes 09:30 / miercoles 08:45 / jueves 09:15. Cambia segun tu schedule |
| **Metricool** | API token + user_id + blog_id (plan Advanced o Custom requerido) |
| **Slack** | Tu propio user ID para self-DM |
| **Folder** | El nombre de la carpeta en tu Cowork (default: `Posts de Linkedin`) |

---

## Requirements

- Cowork (Claude desktop) instalado
- Python 3.10+ con `Pillow`, `playwright`, `requests` (el bootstrap te ayuda a instalar)
- Metricool plan Advanced o Custom (~25-50 EUR/mes)
- Slack workspace donde puedas auto-DM

---

## Roadmap

- [ ] Variantes de voz (multi-cliente / multi-marca)
- [ ] Soporte para Buffer / Hootsuite como alternativas a Metricool
- [ ] Generacion automatica de cover image con Replicate
- [ ] Integracion con Notion para roadmap editorial

---

## Licencia

MIT. Usa, modifica, comparte.

Pipeline disenado por [Alfonso Sainz de Baranda](https://www.linkedin.com/in/alfonsosainzdebaranda/) (Growth Systems) en colaboracion con Claude.
