-- Comprobación de la subpregunta 3 en el split test: ¿se repite el patrón de exclamaciones
-- (mínimo en 2-3 estrellas, máximo en 5) en datos que no se usaron para sacar la conclusión?
-- Mismas medidas que 05_exclamaciones.sql.
-- Salida: results/08_replica_exclamaciones_test.csv
SELECT
    stars,
    count(*)                                                        AS n,
    count(*) FILTER (WHERE n_excl > 0)                              AS n_con_exclamacion,
    round(100.0 * count(*) FILTER (WHERE n_excl > 0) / count(*), 2) AS pct_con_exclamacion,
    round(1000.0 * sum(n_excl) / sum(n_words), 2)                   AS exclamaciones_por_1000_palabras
FROM reviews
WHERE split = 'test' AND NOT is_empty
GROUP BY stars
ORDER BY stars;
