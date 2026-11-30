# ¿Escriben más los usuarios de Yelp cuando están descontentos?

Práctica «Tu analista de Big Data con IA». Analiza las 700.000 reseñas del dataset
[`Yelp/yelp_review_full`](https://huggingface.co/datasets/Yelp/yelp_review_full) con DuckDB y Claude Code,
de forma que cualquiera pueda repetir el análisis y comprobar cada cifra.

- Pregunta y subpreguntas: [`question.md`](question.md)
- Informe con los resultados: [`report.md`](report.md)
- Reglas de trabajo para Claude: [`CLAUDE.md`](CLAUDE.md)

## Requisitos

- [Git](https://git-scm.com/downloads) y [uv](https://docs.astral.sh/uv/getting-started/installation/).
  uv instala Python y las librerías por su cuenta.
- Unos 1 GB libres en disco: unos 350 MB los Parquet y el resto la base de datos DuckDB.
- Para trabajar con la IA: [Claude Code](https://code.claude.com/docs/en/setup) con un plan Pro.

## Repetir el análisis paso a paso

Todos los comandos se ejecutan desde la raíz del repositorio y funcionan igual en Windows (PowerShell),
macOS y Linux.

```bash
# 1. Clonar e instalar dependencias (versiones exactas de uv.lock)
git clone https://github.com/marrtinezz12/yelp-bigdata-ia.git
cd yelp-bigdata-ia
uv sync

# 2. Descargar los datos de Hugging Face a data/raw/ (no se suben a Git)
#    Para bajar exactamente la versión analizada, usa la revisión de results/download_manifest.csv:
#    uv run scripts/download.py --revision <revision>
uv run scripts/download.py

# 3. Crear la base de datos data/yelp.duckdb con las métricas de texto
uv run scripts/prepare.py

# 4. Ejecutar todas las consultas de queries/ y guardar los resultados en results/
uv run scripts/run_queries.py

# 5. Comprobar los resultados por otro camino (debe acabar en "8/8 comprobaciones correctas")
uv run scripts/verify.py
```

Los CSV de `results/` que se obtienen tienen que coincidir con los del repositorio, y cada cifra de
`report.md` indica de qué CSV sale.

**Desarrollar con una muestra.** Para probar cambios sin procesar todo, usa
`uv run scripts/prepare.py --sample 20000` (20.000 reseñas por split, siempre las mismas por la semilla fija).
Antes de dar los resultados por buenos, vuelve a preparar sin `--sample`.

## Trabajar con Claude Code

1. Copia la configuración MCP de ejemplo:
   ```bash
   cp .mcp.json.example .mcp.json      # en PowerShell: Copy-Item .mcp.json.example .mcp.json
   ```
   Arranca el servidor de DuckDB (`mcp-server-motherduck`, versión fijada) sobre `data/yelp.duckdb` en
   **solo lectura**: Claude puede consultar los datos, pero no modificarlos. La ruta es relativa, así que no
   contiene nada de tu ordenador. `.mcp.json` está en `.gitignore`.
2. Abre Claude Code **en la raíz del repositorio** para que lea `CLAUDE.md`, las Skills y el MCP:
   ```bash
   claude
   ```
3. Escribe `/mcp` para comprobar que el servidor `duckdb` está conectado.

Skills incluidas, en `.claude/skills/`:
- `yelp-dataset`: columnas, calidad, trampas y límites del dataset.
- `analisis-por-grupos`: método para comparar una métrica entre grupos de forma honesta.

## Estructura

| Ruta | Contenido |
|---|---|
| `question.md` | Pregunta de investigación y subpreguntas |
| `CLAUDE.md` | Reglas de trabajo para Claude, cada una con su motivo |
| `.claude/skills/` | Skill del dataset y Skill de método |
| `.mcp.json.example` | Configuración del MCP de DuckDB (solo lectura, rutas relativas) |
| `scripts/download.py` | Descarga de Hugging Face y registro de la versión |
| `scripts/prepare.py` | Crea `data/yelp.duckdb` y calcula las métricas de texto |
| `scripts/run_queries.py` | Ejecuta `queries/*.sql` → `results/*.csv` |
| `scripts/verify.py` | Comprobaciones independientes → `results/verificacion.csv` |
| `queries/` | Una consulta SQL por subpregunta, con comentario de cabecera |
| `results/` | Resultados que respaldan cada cifra del informe |
| `report.md` | Informe final |

## Problemas frecuentes

| Problema | Solución |
|---|---|
| `uv` no se reconoce | Cierra la terminal y abre una nueva. |
| `ERROR: faltan los Parquet` | Ejecuta antes `uv run scripts/download.py`. |
| La descarga se corta | Vuelve a ejecutar `download.py`: lo que ya está en caché no se repite. |
| `IO Error: Could not set lock on file` | La base de datos está abierta en otro programa (por ejemplo, Claude Code con el MCP). Cierra Claude Code y repite `prepare.py`. |
| El MCP `duckdb` no aparece en `/mcp` | Comprueba que existe `.mcp.json` (paso 1), que has ejecutado `prepare.py` y que abriste `claude` en la raíz del repositorio. |
