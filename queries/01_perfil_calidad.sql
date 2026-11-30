-- Perfil y calidad de los datos, por split.
-- Responde: ¿cuántas filas hay?, ¿hay textos vacíos o duplicados (exactos y tras limpiar)?,
-- ¿se repiten textos entre train y test?, ¿qué valores toma label?, ¿cuántas reseñas llevan las
-- secuencias literales \n y \"?, ¿qué rango de longitudes hay?
-- Salida: results/01_perfil_calidad.csv
WITH dup AS (
    SELECT split, text, count(*) AS veces FROM reviews GROUP BY split, text
),
dup_clean AS (
    SELECT split, text_clean, count(*) AS veces FROM reviews GROUP BY split, text_clean
),
en_ambos AS (
    SELECT text_clean FROM reviews WHERE split = 'train'
    INTERSECT
    SELECT text_clean FROM reviews WHERE split = 'test'
)
SELECT
    r.split,
    count(*)                                                        AS n,
    min(r.label)                                                    AS label_min,
    max(r.label)                                                    AS label_max,
    count(*) FILTER (WHERE r.label IS NULL OR r.text IS NULL)       AS n_nulos,
    count(*) FILTER (WHERE r.is_empty)                              AS n_vacios,
    count(*) FILTER (WHERE d.veces > 1)                             AS n_filas_texto_exacto_repetido,
    count(*) FILTER (WHERE dc.veces > 1)                            AS n_filas_texto_limpio_repetido,
    count(*) FILTER (WHERE r.text_clean IN (SELECT text_clean FROM en_ambos)) AS n_filas_texto_limpio_en_train_y_test,
    count(*) FILTER (WHERE r.n_literal_newlines > 0)                AS n_con_saltos_literales,
    round(100.0 * count(*) FILTER (WHERE r.n_literal_newlines > 0) / count(*), 2) AS pct_con_saltos_literales,
    count(*) FILTER (WHERE contains(r.text, chr(10)))               AS n_con_saltos_reales,
    count(*) FILTER (WHERE contains(r.text, '\"'))                  AS n_con_comillas_escapadas,
    count(*) FILTER (WHERE r.n_words < 20)                          AS n_menos_de_20_palabras,
    min(r.n_words)                                                  AS palabras_min,
    max(r.n_words)                                                  AS palabras_max,
    max(r.n_chars)                                                  AS caracteres_max
FROM reviews r
JOIN dup d USING (split, text)
JOIN dup_clean dc ON dc.split = r.split AND dc.text_clean = r.text_clean
GROUP BY r.split
ORDER BY r.split DESC;
