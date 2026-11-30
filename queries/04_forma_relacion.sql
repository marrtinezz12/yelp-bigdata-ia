-- Subpregunta 2: ¿la relación es "a menos estrellas, más largo" en todos los escalones,
-- o hay saltos/inversiones (por ejemplo, que las de 5 estrellas no sean las más cortas)?
-- Se calcula, para cada nivel, la diferencia de mediana con el nivel anterior y la
-- correlación de Spearman (rangos) entre estrellas y palabras sobre todas las reseñas de train.
-- Salida: results/04_forma_relacion.csv
WITH por_nivel AS (
    SELECT stars, count(*) AS n, median(n_words) AS palabras_mediana
    FROM reviews
    WHERE split = 'train'
    GROUP BY stars
),
rangos AS (
    SELECT
        rank() OVER (ORDER BY stars)   + (count(*) OVER (PARTITION BY stars) - 1) / 2.0 AS r_stars,
        rank() OVER (ORDER BY n_words) + (count(*) OVER (PARTITION BY n_words) - 1) / 2.0 AS r_words
    FROM reviews
    WHERE split = 'train'
),
spearman AS (
    SELECT round(corr(r_stars, r_words), 4) AS spearman_estrellas_palabras, count(*) AS n_total
    FROM rangos
)
SELECT
    p.stars,
    p.n,
    p.palabras_mediana,
    p.palabras_mediana - lag(p.palabras_mediana) OVER (ORDER BY p.stars) AS diferencia_con_nivel_anterior,
    s.spearman_estrellas_palabras,
    s.n_total AS n_spearman
FROM por_nivel p CROSS JOIN spearman s
ORDER BY p.stars;
