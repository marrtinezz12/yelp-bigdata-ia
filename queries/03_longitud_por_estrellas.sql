-- Subpregunta 1: ¿cómo cambia la longitud de la reseña (en palabras) según las estrellas?
-- Split train. Se da la mediana y el rango intercuartílico (p25-p75) porque la longitud tiene
-- una cola larga a la derecha y la media se deja arrastrar por unas pocas reseñas muy largas.
-- La media se incluye solo para mostrar esa diferencia.
-- Salida: results/03_longitud_por_estrellas.csv
SELECT
    stars,
    count(*)                                                        AS n,
    quantile_cont(n_words, 0.25)                                    AS palabras_p25,
    median(n_words)                                                 AS palabras_mediana,
    quantile_cont(n_words, 0.75)                                    AS palabras_p75,
    quantile_cont(n_words, 0.90)                                    AS palabras_p90,
    round(avg(n_words), 1)                                          AS palabras_media,
    median(n_chars)                                                 AS caracteres_mediana
FROM reviews
WHERE split = 'train'
GROUP BY stars
ORDER BY stars;
