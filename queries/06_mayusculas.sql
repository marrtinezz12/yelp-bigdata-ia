-- Subpregunta 4: ¿las reseñas con menos estrellas "gritan" más (más mayúsculas)?
-- Una reseña corta tipo "OK" tendría un 100 % de mayúsculas sin estar gritando, así que
-- solo se consideran reseñas con al menos 20 letras. Se mide:
--   * proporción global de mayúsculas sobre letras en el grupo
--   * % de reseñas en las que más de la mitad de las letras son mayúsculas ("reseñas gritadas")
-- Split train.
-- Salida: results/06_mayusculas.csv
SELECT
    stars,
    count(*)                                                        AS n_con_20_letras_o_mas,
    round(100.0 * sum(n_upper) / sum(n_letters), 2)                 AS pct_mayusculas_sobre_letras,
    count(*) FILTER (WHERE n_upper > 0.5 * n_letters)               AS n_gritadas,
    round(100.0 * count(*) FILTER (WHERE n_upper > 0.5 * n_letters) / count(*), 3) AS pct_gritadas
FROM reviews
WHERE split = 'train' AND n_letters >= 20
GROUP BY stars
ORDER BY stars;
