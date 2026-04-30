# Subir este repo a github.com/Growth4U-systems/linkedin-pipeline

## Opción 1 — gh CLI (3 minutos)

```bash
# 1. Descomprimir
unzip linkedin-pipeline-repo.zip
cd linkedin-pipeline-bundle

# 2. Inicializar y commitear
git init
git add .
git commit -m "Initial commit: LinkedIn Pipeline v1"
git branch -M main

# 3. Crear repo en la organización Growth4U-systems
gh repo create Growth4U-systems/linkedin-pipeline \
  --public \
  --description "LinkedIn pipeline end-to-end en Cowork: noticias diarias, drafts en tu voz, publicación auto en Metricool" \
  --source=. \
  --remote=origin \
  --push
```

## Opción 2 — UI manual (5 minutos)

```bash
# 1. Descomprimir
unzip linkedin-pipeline-repo.zip
cd linkedin-pipeline-bundle

# 2. Inicializar local
git init
git add .
git commit -m "Initial commit"
git branch -M main
```

Luego:
1. Ve a https://github.com/organizations/Growth4U-systems/repositories/new
2. Nombre: `linkedin-pipeline`
3. Visibilidad: **Public**
4. NO añadas README/LICENSE/.gitignore (ya están en local)
5. Click "Create repository"
6. Te dará 2 comandos:
   ```bash
   git remote add origin https://github.com/Growth4U-systems/linkedin-pipeline.git
   git push -u origin main
   ```

## Tras publicar

URL final: https://github.com/Growth4U-systems/linkedin-pipeline

Edita el repo en GitHub y añade:
- **About** → "LinkedIn pipeline end-to-end en Cowork. De cero a publicación en 2 minutos de tiempo humano."
- **Topics** → `cowork`, `linkedin`, `content-pipeline`, `growth-marketing`, `metricool`, `claude`
- **Website** → tu LinkedIn o el de Growth4U Systems

## Compartir con alguien

Mensaje para LinkedIn / Slack / email:

```
Si quieres replicar mi pipeline LinkedIn en tu Cowork, abre un chat nuevo y pega esto:

Setup el LinkedIn pipeline desde https://github.com/Growth4U-systems/linkedin-pipeline.
Lee BOOTSTRAP_PROMPT.md y guíame por la instalación completa preguntándome lo que necesites.

En 30 minutos lo tienes corriendo.
```

## Iterar después

Cuando mejores algo:
```bash
cd linkedin-pipeline-bundle
git add .
git commit -m "feat: lo que hayas mejorado"
git push
```

Quien ya tenga el repo clonado solo tiene que `git pull` para tener tu mejora. Y los nuevos siguen pegando el mismo bootstrap prompt — el repo siempre estará actualizado.
