# Pregunta de investigación

**¿Escriben más los usuarios de Yelp cuando están descontentos?**

Dataset: [`Yelp/yelp_review_full`](https://huggingface.co/datasets/Yelp/yelp_review_full) (650.000 reseñas en `train` y 50.000 en `test`, cada una con su texto y su nota de 1 a 5 estrellas).

"Escribir más" se mide de tres formas: la **longitud** de la reseña (en palabras), el **énfasis** con exclamaciones y el **énfasis** con mayúsculas. "Descontento" se aproxima con la nota: 1-2 estrellas es descontento, 4-5 es contento y 3 es neutro.

## Subpreguntas

1. **Longitud.** ¿Cómo cambia la longitud de la reseña (mediana y rango intercuartílico de palabras) según las estrellas?
   → `queries/03_longitud_por_estrellas.sql`
2. **Forma de la relación.** ¿Se cumple "a menos estrellas, más larga" en cada escalón (1→2→3→4→5) o hay saltos o inversiones? ¿Qué fuerza tiene la relación (correlación de Spearman)?
   → `queries/04_forma_relacion.sql`
3. **Exclamaciones.** ¿Las reseñas con menos estrellas usan más exclamaciones, medidas de forma que no dependa de la longitud (% de reseñas con «!» y exclamaciones por cada 1.000 palabras)?
   → `queries/05_exclamaciones.sql`
4. **Mayúsculas.** ¿Las reseñas con menos estrellas "gritan" más (% de mayúsculas sobre letras y % de reseñas con más de la mitad de las letras en mayúscula)?
   → `queries/06_mayusculas.sql`
5. **Robustez.** ¿El patrón de longitud se repite en el split `test`, que no se usó para sacar las conclusiones?
   → `queries/07_replica_test.sql`

## Qué NO puede responder este dataset

- **Si la gente descontenta escribe más reseñas** (frecuencia). El dataset está equilibrado a propósito por estrellas (`results/02_distribucion_estrellas.csv`), así que el reparto de notas no refleja el de Yelp.
- **Causas.** Es un estudio observacional: puede mostrar que dos cosas van juntas, pero no que la nota *provoque* la longitud.
- **Evolución en el tiempo, tipo de negocio o perfil del usuario.** El dataset no tiene esas columnas.
