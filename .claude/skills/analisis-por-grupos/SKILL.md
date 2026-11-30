---
name: analisis-por-grupos
description: Método para comparar una métrica entre grupos (por ejemplo, longitud o exclamaciones según las estrellas) de forma honesta y comprobable. Úsala al escribir o revisar consultas de queries/ que agrupen, o al redactar resultados en report.md.
---

# Comparar una métrica entre grupos

Sirve para preguntas del tipo "¿cambia X según el grupo G?" (aquí, G = `stars`). El objetivo no es
encontrar una diferencia, sino medirla bien y saber cuánto fiarse de ella.

## Pasos

### 1. Define la métrica antes de mirar los datos
- Escribe la definición exacta (qué se cuenta y sobre qué texto) y dónde se calcula (`prepare.py`).
- Si la métrica depende del tamaño del texto (exclamaciones, mayúsculas, palabras concretas),
  **normalízala**: por cada 1.000 palabras o como % de reseñas que cumplen la condición.
- Decide los filtros (por ejemplo, ≥ 20 letras para mayúsculas) y escribe el motivo en el comentario
  de la consulta.

### 2. Una consulta por subpregunta, con cabecera
Cada `queries/NN_nombre.sql` empieza con un comentario que dice:
qué subpregunta responde, qué filtros aplica y por qué, y a qué CSV va.

### 3. Resume cada grupo con lo adecuado para su distribución
| Métrica | Resumen | Por qué |
|---|---|---|
| Recuentos (palabras, caracteres) | Mediana + p25 y p75 (+ p90 si hay cola) | Distribución con cola larga |
| Proporciones (sí/no) | % y el recuento detrás (n_con / n) | Para que se vea el tamaño |
| Tasas (por 1.000 palabras) | Suma del evento / suma del total del grupo | No promediar cocientes de cada fila |

Incluye **siempre** la columna `n` de cada grupo.

### 4. Mira la forma, no solo los extremos
- Compara cada nivel con el anterior (`lag()`), no solo 1 frente a 5: una relación puede ser monótona,
  en U o tener un salto.
- Para resumir la tendencia de una métrica ordinal frente a otra numérica, usa la correlación de
  **Spearman** (rangos), no la de Pearson: la nota es ordinal y la longitud tiene cola.

### 5. Separa explorar de confirmar
- Concluye con `train`. Después repite la medida principal en `test` (`07_replica_test.sql`).
- El patrón se considera robusto si el **orden** de los grupos se mantiene en test y las diferencias
  tienen el mismo signo.

### 6. Comprueba por otro camino
Antes de escribir un número en el informe:
1. **Cuadra los totales**: la suma de `n` de los grupos tiene que ser igual al total de filas del split.
2. **Recalcula por otro camino**: `scripts/verify.py` repite medianas y tasas con pandas.
3. **Revisa a mano** unas cuantas filas (`results/muestra_revision_manual.csv`): ¿las métricas cuadran
   con lo que se ve en el texto?
Si algo no cuadra, se corrige la definición en un único sitio y se vuelve a ejecutar todo.

### 7. Redacta con cuidado
- "La mediana de las reseñas de 1 estrella es de X palabras (n = …), frente a Y en las de 5 estrellas (n = …)".
- Di el tamaño de la diferencia (absoluta y relativa), no solo que "son más largas".
- Con cientos de miles de filas casi cualquier diferencia es "significativa": céntrate en si es
  **grande** o **pequeña** en la práctica.
- Asociación, no causa: "van juntas", nunca "provoca".
- Cita el CSV de `results/` del que sale cada cifra.

## Errores típicos que esta Skill evita
- Comparar medias de una variable con cola larga.
- Comparar totales de exclamaciones entre grupos con textos de distinta longitud.
- Promediar porcentajes de cada reseña (las reseñas cortas pesan igual que las largas).
- Dar una cifra sin n o sin decir de qué split sale.
- Probar 20 cortes distintos y quedarse con el que "sale mejor" sin decirlo.
