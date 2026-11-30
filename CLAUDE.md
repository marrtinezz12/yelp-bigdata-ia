# Reglas de trabajo para Claude: análisis de Yelp/yelp_review_full

Proyecto: responder la pregunta de `question.md` («¿Escriben más los usuarios de Yelp cuando están
descontentos?») sobre 700.000 reseñas, de forma que otra persona pueda repetirlo y comprobar cada cifra.

Antes de analizar nada, lee la Skill `yelp-dataset` (columnas, trampas y límites). Para comparar grupos,
sigue la Skill `analisis-por-grupos`.

## Cómo está montado

- Datos: `data/yelp.duckdb` (no se sube a Git). Tablas `reviews_raw` (copia literal) y `reviews` (métricas).
- Flujo: `scripts/download.py` → `scripts/prepare.py` → `scripts/run_queries.py` → `scripts/verify.py`.
- Cada consulta del análisis vive en `queries/NN_nombre.sql` y su resultado en `results/NN_nombre.csv`.
- El MCP `duckdb` abre la base de datos en solo lectura: úsalo para explorar, no para guardar resultados.

## Reglas

### 1. La nota es `stars`, nunca `label`
`label` va de 0 a 4 (0 = 1 estrella). Si usas `label` como si fueran estrellas, todas las cifras quedan
desplazadas un nivel y las conclusiones se invierten en silencio.
**Haz:** usa siempre `stars` (= `label + 1`, calculado en `prepare.py` y comprobado en `verify.py`).

### 2. No hables de "qué nota es más frecuente"
El dataset está equilibrado a propósito: el mismo número de reseñas por estrella
(`results/02_distribucion_estrellas.csv`). Cualquier frase del tipo "la mayoría de reseñas de Yelp son…"
sería falsa.
**Haz:** compara cosas *dentro* de cada nivel de estrellas (longitud, exclamaciones…), nunca su frecuencia.

### 3. Longitud: mediana y rango intercuartílico, no media
La longitud tiene una cola larga (unas pocas reseñas muy largas). La media se va hacia arriba y exagera
las diferencias entre grupos.
**Haz:** da la mediana con p25-p75. La media solo puede aparecer junto a la mediana para mostrar ese efecto.

### 4. Las métricas de texto se definen UNA vez, en `prepare.py`
"Palabra" = secuencia de caracteres sin espacios, después de cambiar el `\n` literal por un espacio.
Si cada consulta contara las palabras a su manera, las cifras de distintas tablas no cuadrarían.
**Haz:** usa las columnas `n_words`, `n_chars`, `n_excl`, `n_upper` y `n_letters`. No recalcules longitudes
con otra fórmula en una consulta. Si hace falta una métrica nueva, añádela en `prepare.py` y en `verify.py`.

### 5. El `\n` del texto son dos caracteres, no un salto de línea
En el texto original los saltos de línea están escritos como la secuencia literal `\n` (barra + n) y las
comillas como `\"` (la mitad de las reseñas tiene algún `\n`; ver `results/01_perfil_calidad.csv`).
Contadas tal cual, inflan los caracteres y unen palabras ("good.\nThe" sería una sola).
Por lo mismo, los duplicados solo aparecen al comparar el texto limpio, no el original.
**Haz:** trabaja sobre `text_clean` o las métricas ya calculadas (también para buscar duplicados).
Usa `text` solo para auditar filas.

### 6. Exclamaciones y mayúsculas, siempre relativas a la longitud
Si las reseñas negativas son más largas, también tendrán más «!» en total aunque no sean más enfáticas.
Y un "OK" tiene 100 % de mayúsculas sin estar gritando.
**Haz:** exclamaciones por 1.000 palabras o % de reseñas con «!»; mayúsculas solo en reseñas con ≥ 20 letras.

### 7. Cada cifra lleva su n y sale de un CSV de `results/`
Una cifra sin n no se puede valorar (no es lo mismo una mediana de 10 reseñas que de 130.000), y una cifra
que no está guardada no se puede comprobar.
**Haz:** escribe toda consulta en `queries/`, ejecútala con `run_queries.py` y cita en `report.md` el fichero
del que sale cada número. Nunca escribas en el informe una cifra que hayas visto solo en el chat o en el MCP.

### 8. Train para concluir, test para comprobar
Si se mira el mismo conjunto de datos para buscar el patrón y para confirmarlo, cualquier casualidad
parece un hallazgo.
**Haz:** saca las conclusiones con `split = 'train'` y usa `test` solo para la réplica (`07_replica_test.sql`).
Filtra siempre por `split`; no mezcles los dos sin decirlo.

### 9. Correlación no es causa, y no hay más columnas
Solo hay texto y nota. No hay fecha, negocio, ciudad ni usuario.
**Haz:** escribe "las reseñas de 1 estrella son más largas", nunca "estar descontento hace escribir más".
No inventes análisis por tiempo, ciudad o tipo de negocio.

### 10. Muestras para desarrollar, datos completos para el informe
Las pruebas con los 700.000 registros gastan tiempo y cuota.
**Haz:** desarrolla con `uv run scripts/prepare.py --sample 20000`. Antes de escribir `report.md`, vuelve a
preparar sin `--sample` y repite `run_queries.py` y `verify.py`. Comprueba en `results/prepare_summary.csv`
que pone `completo`.

### 11. Verifica antes de dar algo por bueno
**Haz:** después de cambiar cualquier consulta o métrica, ejecuta `uv run scripts/verify.py`. Si algo falla,
no sigas: corrige el fallo y apunta en `report.md` (sección "Errores detectados") qué pasó y qué cambiaste.

### 12. No des por hecha la forma de la relación
Al plantear el análisis se supuso "a menos estrellas, más larga". Los datos lo desmintieron: las reseñas
más largas son las de 2 estrellas, no las de 1 (`results/04_forma_relacion.csv`). Y los datos sintéticos
con los que se probó el código se habían generado con esa misma suposición, así que no podían detectarla.
**Haz:** describe cada escalón (1→2, 2→3…) antes de resumir con una frase. Los datos inventados sirven
para probar que el código funciona, nunca para anticipar resultados.

## Estilo

- Responde en español. Nombres de columnas y código en inglés, como están.
- Rutas siempre relativas a la raíz del repositorio. Nunca escribas rutas de este ordenador (`C:\Users\...`).
- No subas `data/`, `.mcp.json` ni claves: ya están en `.gitignore`.
