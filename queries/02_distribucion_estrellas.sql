-- Distribución de reseñas por estrellas y split.
-- Sirve para saber si el reparto es natural o está equilibrado artificialmente
-- (si lo está, NO se puede hablar de "qué nota es más frecuente en Yelp").
-- Salida: results/02_distribucion_estrellas.csv
SELECT
    split,
    stars,
    count(*)                                                        AS n,
    round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY split), 2) AS pct_del_split
FROM reviews
GROUP BY split, stars
ORDER BY split DESC, stars;
