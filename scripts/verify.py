"""Comprueba los resultados de results/ por un camino independiente del SQL.

Uso:
    uv run scripts/verify.py

Qué comprueba (y guarda en results/verificacion.csv):
  1. Cuadre de totales: la suma de n por estrellas coincide con las filas preparadas.
  2. stars = label + 1 en todas las filas y solo toma valores 1..5.
  3. Recuento de palabras: se recalcula en Python, desde el texto ORIGINAL, sobre una muestra
     aleatoria de 2.000 reseñas por split (o menos, si el split es más pequeño), y se compara con n_words de la base de datos.
  4. Medianas de palabras por estrellas (train y test) recalculadas con pandas y comparadas con
     results/03_longitud_por_estrellas.csv y results/07_replica_test.csv.
  5. Exclamaciones por 1.000 palabras recalculadas con pandas frente a results/05_exclamaciones.csv.

Además exporta results/muestra_revision_manual.csv: 4 reseñas al azar por nivel de estrellas
(identificador y métricas, SIN el texto, porque los datos no se suben). Para revisarlas a mano, se lee el
texto de cada una en la base de datos:
    SELECT text FROM reviews WHERE split = 'train' AND row_id = <row_id>;
"""

import re
import sys
from pathlib import Path

import duckdb
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DB_PATH, RESULTS_DIR, SEED  # noqa: E402

checks: list[dict] = []


def check(nombre: str, esperado, obtenido, ok: bool, detalle: str = "") -> None:
    checks.append({"comprobacion": nombre, "esperado": esperado, "obtenido": obtenido,
                   "ok": ok, "detalle": detalle})
    print(f"[{'OK' if ok else 'FALLO'}] {nombre}: esperado={esperado} obtenido={obtenido} {detalle}")


def words_python(text: str) -> int:
    """Definición de palabra reimplementada en Python, sin reutilizar el SQL de prepare.py."""
    clean = text.replace("\\n", " ").replace("\n", " ").replace('\\"', '"')
    return len(re.findall(r"[^ \t\n\r\f]+", clean))


def main() -> None:
    if not DB_PATH.exists():
        sys.exit("ERROR: no existe data/yelp.duckdb. Ejecuta antes: uv run scripts/prepare.py")
    for needed in ("02_distribucion_estrellas.csv", "03_longitud_por_estrellas.csv",
                   "05_exclamaciones.csv", "07_replica_test.csv", "prepare_summary.csv"):
        if not (RESULTS_DIR / needed).exists():
            sys.exit(f"ERROR: falta results/{needed}. Ejecuta antes: uv run scripts/run_queries.py")

    con = duckdb.connect(str(DB_PATH), read_only=True)
    df = con.execute(
        "SELECT r.split, r.row_id, r.label, r.stars, r.n_words, r.n_excl, r.is_empty, raw.text AS text_original "
        "FROM reviews r JOIN reviews_raw raw USING (split, row_id) "
        # Sin ORDER BY, DuckDB devuelve el JOIN en un orden distinto en cada ejecución y las
        # muestras "con semilla fija" dejarían de ser repetibles.
        "ORDER BY r.split, r.row_id"
    ).df()

    # 1. Cuadre de totales
    prep = pd.read_csv(RESULTS_DIR / "prepare_summary.csv")
    dist = pd.read_csv(RESULTS_DIR / "02_distribucion_estrellas.csv")
    for split in ("train", "test"):
        esperado = int(prep.loc[prep.split == split, "rows_reviews"].iloc[0])
        obtenido = int(dist.loc[dist.split == split, "n"].sum())
        check(f"Total {split}: suma de n por estrellas = filas preparadas", esperado, obtenido, esperado == obtenido)

    # 2. stars = label + 1
    malas = int((df.stars != df.label + 1).sum())
    check("stars = label + 1 en todas las filas", 0, malas, malas == 0)
    fuera = sorted(set(df.stars.unique()) - {1, 2, 3, 4, 5})
    check("stars solo toma valores 1..5", "[]", str(fuera), not fuera)

    # 3. Recuento de palabras sobre muestra, desde el texto original
    tam = int(min(2000, df.groupby("split").size().min()))
    muestra = df.groupby("split").sample(n=tam, random_state=SEED)
    muestra = muestra.assign(n_words_py=muestra.text_original.map(words_python))
    distintas = muestra[muestra.n_words_py != muestra.n_words]
    check("n_words SQL = recuento en Python (muestra)", 0, len(distintas), len(distintas) == 0,
          f"n_muestra={len(muestra)}")

    # 4. Medianas por estrellas
    for split, fichero, col in (("train", "03_longitud_por_estrellas.csv", "palabras_mediana"),
                                ("test", "07_replica_test.csv", "palabras_mediana_test")):
        sql = pd.read_csv(RESULTS_DIR / fichero).set_index("stars")[col]
        py = df[df.split == split].groupby("stars").n_words.median()
        diff = (sql - py).abs().max()
        check(f"Medianas de palabras por estrellas ({split}): SQL = pandas", 0, float(diff), diff == 0)

    # 5. Exclamaciones por 1.000 palabras
    sql = pd.read_csv(RESULTS_DIR / "05_exclamaciones.csv").set_index("stars")["exclamaciones_por_1000_palabras"]
    g = df[(df.split == "train") & (~df.is_empty)].groupby("stars")
    py = (1000 * g.n_excl.sum() / g.n_words.sum()).round(2)
    diff = (sql - py).abs().max()
    check("Exclamaciones por 1.000 palabras: SQL = pandas", 0, float(diff), diff < 0.011)

    # Muestra para revisión manual
    manual = (df[df.split == "train"].groupby("stars").sample(n=4, random_state=SEED)
              [["split", "row_id", "stars", "n_words", "n_excl"]])
    manual.to_csv(RESULTS_DIR / "muestra_revision_manual.csv", index=False)

    pd.DataFrame(checks).to_csv(RESULTS_DIR / "verificacion.csv", index=False)
    fallos = sum(not c["ok"] for c in checks)
    print(f"\n{len(checks) - fallos}/{len(checks)} comprobaciones correctas -> results/verificacion.csv")
    print("Muestra para revisar a mano -> results/muestra_revision_manual.csv")
    if fallos:
        sys.exit(1)


if __name__ == "__main__":
    main()
