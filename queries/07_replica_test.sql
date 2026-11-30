-- Subpregunta 5: ¿el patrón de longitud se repite en el split test (datos que no se usaron
-- para sacar las conclusiones)? Si las medianas cambian de orden entre train y test,
-- el patrón no es robusto.
-- Salida: results/07_replica_test.csv
SELECT
    stars,
    count(*) FILTER (WHERE split = 'train')                         AS n_train,
    median(n_words) FILTER (WHERE split = 'train')                  AS palabras_mediana_train,
    count(*) FILTER (WHERE split = 'test')                          AS n_test,
    median(n_words) FILTER (WHERE split = 'test')                   AS palabras_mediana_test,
    median(n_words) FILTER (WHERE split = 'test')
      - median(n_words) FILTER (WHERE split = 'train')              AS diferencia_test_menos_train
FROM reviews
GROUP BY stars
ORDER BY stars;
