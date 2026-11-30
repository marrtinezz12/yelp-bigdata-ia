# Informe: ¿Escriben más los usuarios de Yelp cuando están descontentos?

**Dataset:** [`Yelp/yelp_review_full`](https://huggingface.co/datasets/Yelp/yelp_review_full), revisión
`c1f9ee939b7d05667af864ee1cb066393154bf85` (`results/download_manifest.csv`).
**Datos analizados:** completos, sin muestreo: 650.000 reseñas de `train` y 50.000 de `test`
(`results/prepare_summary.csv`).
**Cómo repetirlo:** los cuatro comandos del [README](README.md). Cada cifra indica entre corchetes el CSV
de `results/` del que sale.

## Respuesta corta

**En parte.** Las reseñas de descontento (1-2 estrellas) son más largas que las de contento (4-5), pero:

- las más largas son las de **2 estrellas**, no las de 1;
- la relación es **débil**: hay mucho solapamiento entre notas;
- el descontento **no** se nota en más énfasis. Las exclamaciones son más frecuentes en las reseñas de
  **5 estrellas**, y las mayúsculas apenas cambian.

## Calidad de los datos [01_perfil_calidad.csv, 02_distribucion_estrellas.csv]

| Comprobación | train | test |
|---|---|---|
| Filas | 650.000 | 50.000 |
| Nulos / textos vacíos | 0 / 0 | 0 / 0 |
| Reseñas por nota | 130.000 en cada una (20 %) | 10.000 en cada una (20 %) |
| Con `\n` literal (dos caracteres) | 325.654 (50,10 %) | 25.130 (50,26 %) |
| Con saltos de línea reales | 0 | 0 |
| Con comillas escapadas `\"` | 116.943 | 9.047 |
| Filas con texto exacto repetido | 0 | 0 |
| Filas con texto repetido tras limpiar | 110 | 0 |
| Filas cuyo texto limpio está en train y en test | 13 | 12 |
| Reseñas de menos de 20 palabras | 35.354 | 2.663 |
| Palabras: mínimo / máximo | 1 / 1.052 | 1 / 1.011 |

Consecuencias para el análisis: se usa `stars = label + 1`; se limpia el `\n` literal antes de contar;
no se habla de qué nota es más frecuente (el reparto es artificial); y los pocos duplicados (< 0,02 %) se
dejan, pero se mencionan en las limitaciones.

## Resultados por subpregunta

### 1. Longitud según las estrellas (train) [03_longitud_por_estrellas.csv]

| Estrellas | n | Mediana de palabras | p25 – p75 | p90 | Media |
|---|---|---|---|---|---|
| 1 | 130.000 | 109 | 57 – 198 | 329 | 152,4 |
| 2 | 130.000 | **117** | 64 – 201 | 316 | 153,2 |
| 3 | 130.000 | 108 | 59 – 184 | 287 | 139,9 |
| 4 | 130.000 | 94 | 50 – 165 | 259 | 124,5 |
| 5 | 130.000 | **75** | 40 – 136 | 226 | 105,8 |

- Una reseña típica de 2 estrellas tiene 117 palabras, frente a 75 en las de 5 estrellas: **42 palabras
  más (+56 %)**. Las de 1 estrella tienen 109: **34 más que las de 5 (+45 %)** (n = 130.000 por grupo).
- La media es siempre mayor que la mediana (por ejemplo, 152,4 frente a 109 en 1 estrella): hay una
  cola de reseñas muy largas. Por eso se usa la mediana (CLAUDE.md, regla 3).

### 2. Forma de la relación (train) [04_forma_relacion.csv]

| Escalón | Cambio de mediana |
|---|---|
| 1 → 2 estrellas | **+8 palabras** |
| 2 → 3 | −9 |
| 3 → 4 | −14 |
| 4 → 5 | −19 |

- **No** se cumple "a menos estrellas, más larga" en todos los escalones: la longitud **sube** de 1 a 2
  estrellas y a partir de ahí baja cada vez más deprisa. La forma es una U invertida con el máximo en 2.
- Correlación de Spearman entre estrellas y palabras: **ρ = −0,147** (n = 650.000). Es negativa pero
  **débil**: la nota explica muy poco de la longitud. Se ve también en la tabla anterior: los rangos
  p25-p75 de todas las notas se solapan mucho (1 estrella: 57-198; 5 estrellas: 40-136).

### 3. Exclamaciones (train) [05_exclamaciones.csv]

| Estrellas | n | Reseñas con «!» | % con «!» | «!» por 1.000 palabras |
|---|---|---|---|---|
| 1 | 130.000 | 55.916 | 43,01 % | 10,42 |
| 2 | 130.000 | 40.952 | 31,50 % | **5,18** |
| 3 | 130.000 | 43.047 | 33,11 % | 5,58 |
| 4 | 130.000 | 64.956 | 49,97 % | 10,57 |
| 5 | 130.000 | 80.704 | **62,08 %** | **18,39** |

- Las reseñas de descontento **no** usan más exclamaciones. El patrón tiene forma de U: mínimo en 2-3
  estrellas, valor medio en 1 y 4, y máximo claro en 5. Una reseña de 5 estrellas usa unas 3,5 veces más
  «!» por palabra que una de 2 (18,39 frente a 5,18).
- Las dos medidas, que no dependen de la longitud, dan el mismo orden.

### 4. Mayúsculas (train, reseñas con ≥ 20 letras) [06_mayusculas.csv]

| Estrellas | n | % de mayúsculas sobre letras | Reseñas "gritadas" (> 50 % mayúsculas) |
|---|---|---|---|
| 1 | 129.457 | 3,79 % | 27 (0,021 %) |
| 2 | 129.692 | 3,29 % | 9 (0,007 %) |
| 3 | 129.597 | 3,31 % | 4 (0,003 %) |
| 4 | 129.495 | 3,46 % | 9 (0,007 %) |
| 5 | 129.299 | 3,79 % | 17 (0,013 %) |

- Las diferencias son **muy pequeñas**: medio punto como mucho (3,29 % a 3,79 %), y con la misma forma de
  U, con el mismo valor en 1 y en 5 estrellas.
- Las reseñas "gritadas" son rarísimas: 66 en total de 647.540. Con tan pocos casos no se puede afirmar
  que unas notas "griten" más que otras.

### 5. ¿Se repite en test? [07_replica_test.csv, 08_replica_exclamaciones_test.csv]

| Estrellas | Mediana train (n = 130.000) | Mediana test (n = 10.000) | Diferencia |
|---|---|---|---|
| 1 | 109 | 110 | +1 |
| 2 | 117 | 116 | −1 |
| 3 | 108 | 110 | +2 |
| 4 | 94 | 95 | +1 |
| 5 | 75 | 75 | 0 |

- El patrón de longitud se repite: en test las medianas cambian como mucho 2 palabras, el máximo sigue
  en 2 estrellas y el mínimo en 5. El único cambio es que **1 y 3 estrellas empatan en test** (110). En
  train les separaba 1 palabra, así que su orden relativo **no** es un resultado robusto.
- Las exclamaciones también se repiten en test: 10,35 / 5,20 / 5,63 / 10,64 / 18,41 «!» por 1.000
  palabras de 1 a 5 estrellas (n = 10.000 por nota).

## Conclusión

Con 650.000 reseñas, las de descontento son algo más largas que las de contento: una mediana de 109-117
palabras en 1-2 estrellas, frente a 75-94 en 4-5 (n = 130.000 por nota) [03]. Pero no es "cuanto peor,
más largo", porque la cima está en 2 estrellas. Y la relación es débil (ρ = −0,147; n = 650.000) [04]. El descontento tampoco se expresa con más
énfasis: las exclamaciones dominan en las reseñas de 5 estrellas, y las mayúsculas no distinguen
prácticamente entre notas. Todo se repite en el split `test`.

Una lectura posible, que estos datos **no** permiten comprobar: quien pone 2 estrellas suele explicar
con detalle qué falló, mientras que quien pone 1 a veces solo se desahoga en pocas líneas. Para
comprobarlo habría que analizar el contenido de las reseñas, no solo su longitud.

## Cómo se ha comprobado cada resultado

1. **Cuadre de totales y de `stars`** [verificacion.csv]: la suma de n por nota coincide con el total de
   cada split (650.000 y 50.000); `stars = label + 1` en todas las filas; solo hay valores del 1 al 5.
2. **Recuento de palabras por otro camino** [verificacion.csv]: se recalculó en Python desde el texto
   original, con una implementación propia, sobre 4.000 reseñas al azar (2.000 por split). Coincide en
   las 4.000.
3. **Medianas y exclamaciones recalculadas con pandas** [verificacion.csv]: coinciden exactamente con
   las del SQL (diferencia 0) en train y en test.
4. **Revisión manual** [muestra_revision_manual.csv]: se leyeron en la base de datos tres reseñas de la
   muestra (filas 490751, 52242 y 63941 de train) y se contaron a mano sus palabras y sus «!». Los recuentos
   (15/0, 24/0 y 69/4) coinciden con `n_words` y `n_excl`. En la fila 52242 se ve además por qué hay que
   limpiar el `\n` literal: sin limpiarlo, `Fridays.\n\nClose` contaría como una sola palabra.
5. **Réplica en datos no usados** [07, 08]: los patrones de longitud y de exclamaciones se repiten en `test`.
6. **Resultado final de `scripts/verify.py`:** 8/8 comprobaciones correctas.

## Limitaciones

- **Muestra no representativa de Yelp.** El dataset tiene exactamente 130.000 reseñas por nota. Los
  resultados comparan notas entre sí, pero no dicen nada de cuántas reseñas negativas hay en Yelp.
- **Asociación, no causa.** No se puede decir que el descontento *haga* escribir más.
- **Sin contexto.** No hay fecha, negocio, ciudad ni usuario, así que no se puede controlar, por ejemplo,
  que ciertos tipos de negocio reciban reseñas más largas y peores notas a la vez.
- **Definiciones.** "Palabra" es cualquier secuencia sin espacios (un guion suelto cuenta). Las
  mayúsculas solo cuentan letras ASCII. La nota es una aproximación al "descontento".
- **Duplicados.** Hay 110 filas de train con texto repetido tras limpiar, y 25 filas (13 + 12) con un
  texto que aparece en train y en test. Son menos del 0,02 %: no afectan a las medianas, pero la réplica
  en test no es del todo independiente para esas 12 filas.
- **Efecto pequeño.** Con estos tamaños casi cualquier diferencia sería "significativa". Por eso se dan
  tamaños (palabras de diferencia, ρ) y no p-valores.

## Errores detectados durante el trabajo

| # | Qué pasó | Cómo se detectó | Qué se cambió para que no vuelva a pasar |
|---|---|---|---|
| 1 | La hipótesis de partida era "a menos estrellas, más larga", y Claude generó los datos de prueba del código con esa misma forma. Las pruebas "confirmaban" el patrón porque lo llevaban dentro. | Con los datos reales, `04_forma_relacion.csv` mostró +8 palabras de 1 a 2 estrellas. | Regla 12 en `CLAUDE.md`: describir cada escalón antes de resumir, y los datos sintéticos solo sirven para probar el código. |
| 2 | La primera versión de `01_perfil_calidad.sql` buscaba duplicados sobre el texto original y daba 0, lo que parecía decir que no había ninguno. | Al repetir el recuento sobre `text_clean` aparecieron 110 filas repetidas en train (columna `n_filas_texto_limpio_repetido`). | La consulta mide ahora duplicados exactos, tras limpiar y entre splits. La regla 5 de `CLAUDE.md` y la Skill `yelp-dataset` dicen que se busquen sobre `text_clean`. |
| 3 | La Skill del dataset decía que "puede haber textos repetidos" sin haberlo medido. | Se comparó con los resultados reales de `01_perfil_calidad.csv`. | La Skill solo da ahora cifras medidas, cada una con el CSV del que sale. |
| 4 | `verify.py` fallaba: con pandas 3, `groupby().apply()` elimina la columna de agrupación y la muestra se quedaba sin `stars`. | Error al ejecutar `verify.py` con los datos de prueba. | Se usa `groupby().sample()`, y `verify.py` se ejecuta siempre tras cualquier cambio (regla 11). |
| 5 | La configuración MCP usaba `--read-only`, que en `mcp-server-motherduck` 1.1.1 está obsoleta (el modo de solo lectura ya viene por defecto). | Revisando el código del servidor antes de fijar la versión. | Se fija la versión `==1.1.1` en `.mcp.json.example`, y el README explica que el servidor abre la base de datos en solo lectura. Se mantiene la opción para dejarlo explícito; solo genera un aviso. |
| 6 | La muestra de `verify.py` cambiaba de una ejecución a otra aunque tenía semilla fija. | Al volver a ejecutar `verify.py`, `muestra_revision_manual.csv` salió con otras filas. DuckDB devuelve un JOIN sin `ORDER BY` en un orden distinto cada vez, y pandas muestreaba sobre ese orden. | Se añadió `ORDER BY split, row_id` a la consulta de `verify.py` y se comprobó que dos ejecuciones seguidas dan un fichero idéntico. La revisión manual se rehízo con la muestra nueva. |
