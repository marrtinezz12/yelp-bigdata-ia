---
name: yelp-dataset
description: Columnas, calidad, trampas y límites del dataset Yelp/yelp_review_full y de la base de datos data/yelp.duckdb. Úsala antes de escribir cualquier consulta o de sacar conclusiones sobre estas reseñas.
---

# Dataset Yelp/yelp_review_full

Fuente: <https://huggingface.co/datasets/Yelp/yelp_review_full>. Reseñas de Yelp recopiladas para
clasificar textos por nota (Zhang, Zhao y LeCun, 2015). Se descarga con `scripts/download.py`, y la versión
exacta (commit) queda en `results/download_manifest.csv`.

## Columnas originales

| Columna | Tipo | Qué es |
|---|---|---|
| `label` | entero 0-4 | Nota de la reseña **menos uno**: 0 = 1 estrella … 4 = 5 estrellas |
| `text` | texto | Reseña completa, en inglés |

No hay más columnas: ni fecha, ni negocio, ni ciudad, ni usuario, ni votos de "útil".

## Tablas de `data/yelp.duckdb`

**`reviews_raw`**: copia literal de los Parquet, con `split` (`train` / `test`) y `row_id` (posición de la
fila dentro de su split, empezando en 1). Úsala para auditar una fila concreta.

**`reviews`**: una fila por reseña, con las columnas de `reviews_raw` más:

| Columna | Definición |
|---|---|
| `stars` | `label + 1` (1-5). **Usa siempre esta.** |
| `n_literal_newlines` | Veces que aparece la secuencia literal `\n` en `text` |
| `text_clean` | `text` con `\n` literal y saltos reales → espacio, `\"` → `"`, espacios repetidos colapsados |
| `n_chars` | Caracteres de `text_clean` |
| `n_words` | Secuencias sin espacios en `text_clean` |
| `n_excl` | Número de «!» |
| `n_upper` / `n_letters` | Letras A-Z en mayúscula / letras A-Z y a-z (ASCII) |
| `is_empty` | `text_clean` vacío |

## Tamaño y reparto (comprobado con los datos completos)

- `train`: 650.000 filas; `test`: 50.000 (`results/prepare_summary.csv`, revisión del dataset
  `c1f9ee93…` en `results/download_manifest.csv`).
- Sin nulos ni textos vacíos. `label` va de 0 a 4 (`results/01_perfil_calidad.csv`).
- Exactamente 130.000 reseñas por nota en train y 10.000 en test (`results/02_distribucion_estrellas.csv`).

## Trampas conocidas

1. **`label` no son estrellas.** Va de 0 a 4. Confundirlo desplaza todo un nivel.
2. **Reparto equilibrado artificialmente.** Hay exactamente el 20 % de reseñas en cada nota. Por eso
   **no** se puede estimar qué nota es más frecuente en Yelp, ni la "nota media" de Yelp.
3. **Saltos de línea escritos como texto.** No hay ni un salto de línea real (`n_con_saltos_reales` = 0):
   los párrafos están separados por la secuencia literal `\n` (dos caracteres), presente en el 50,10 % de
   las reseñas de train (325.654). Las comillas aparecen como `\"` en 116.943 reseñas de train. Sin limpiar,
   `good.\nThe` contaría como una sola palabra.
4. **Duplicados que solo se ven tras limpiar.** Con el texto original no hay ni una reseña repetida, pero
   tras normalizar `\n` y espacios hay 110 filas de train con texto repetido, y 13 filas de train y 12 de
   test cuyo texto limpio aparece en los dos splits. Son muy pocas (< 0,02 %) y no cambian las medianas,
   pero hay que mencionarlo y, si se buscan duplicados, hacerlo **sobre `text_clean`**.
5. **Mayúsculas solo ASCII.** `n_upper` y `n_letters` no cuentan letras con tilde ni de otros alfabetos.
   En inglés afecta muy poco, pero es una definición, no la realidad.
6. **Reseñas muy cortas.** 35.354 reseñas de train tienen menos de 20 palabras (la más corta, 1). Su % de
   mayúsculas o de exclamaciones es extremo, por eso `06_mayusculas.sql` exige al menos 20 letras.
7. **"Palabra" es una definición.** Se cuenta cualquier secuencia sin espacios, así que un guion suelto
   (`great - very`) cuenta como palabra. No se ha medido cuánto afecta: no es un recuento lingüístico.

## Límites (qué no se puede concluir)

- Nada sobre la población real de reseñas de Yelp (la muestra no es aleatoria ni proporcional).
- Nada causal: solo asociaciones entre nota y forma del texto.
- Nada por tiempo, lugar, negocio o usuario: no existen esas columnas.
- Los resultados valen para reseñas en inglés de esta recopilación, no para Yelp en general.

## Comprobaciones rápidas (MCP duckdb o consultas)

```sql
-- ¿stars cuadra con label?
SELECT count(*) FROM reviews WHERE stars <> label + 1;          -- debe dar 0
-- Ver una reseña concreta tal como viene
SELECT split, row_id, stars, text FROM reviews WHERE split = 'train' AND row_id = 1;
```
