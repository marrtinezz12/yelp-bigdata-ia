-- Subpregunta 3: ¿las reseñas con menos estrellas usan más exclamaciones?
-- Como las reseñas negativas son de distinta longitud, contar exclamaciones "por reseña"
-- mezclaría longitud y énfasis. Se dan dos medidas que no dependen de la longitud:
--   * % de reseñas con al menos un '!'
--   * exclamaciones por cada 1.000 palabras (suma de '!' / suma de palabras del grupo)
-- Split train, reseñas no vacías.
-- Salida: results/05_exclamaciones.csv
SELECT
    stars,
    count(*)                                                        AS n,
    count(*) FILTER (WHERE n_excl > 0)                              AS n_con_exclamacion,
    round(100.0 * count(*) FILTER (WHERE n_excl > 0) / count(*), 2) AS pct_con_exclamacion,
    sum(n_excl)                                                     AS total_exclamaciones,
    sum(n_words)                                                    AS total_palabras,
    round(1000.0 * sum(n_excl) / sum(n_words), 2)                   AS exclamaciones_por_1000_palabras
FROM reviews
WHERE split = 'train' AND NOT is_empty
GROUP BY stars
ORDER BY stars;
