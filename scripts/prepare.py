"""Crea la base de datos DuckDB data/yelp.duckdb a partir de los Parquet de data/raw/.

Uso:
    uv run scripts/prepare.py                 # dataset completo (700.000 filas)
    uv run scripts/prepare.py --sample 20000  # muestra repetible por split, para desarrollar sin gastar cuota

Tablas que crea:
    reviews_raw  copia literal de los Parquet + split + row_id (para poder auditar cualquier fila)
    reviews      una fila por reseña con stars = label + 1, texto limpio y métricas de texto

Las métricas se calculan aquí UNA sola vez, con una definición única, para que todas las
consultas de queries/ cuenten lo mismo (ver CLAUDE.md, regla 4).
"""

import argparse
import csv
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DB_PATH, RAW_DIR, RESULTS_DIR, SEED, SPLITS  # noqa: E402

METRICS_SQL = r"""
CREATE OR REPLACE TABLE reviews AS
WITH base AS (
    SELECT
        split,
        row_id,
        label,
        label + 1                                                        AS stars,
        text,
        -- El texto original codifica los saltos de línea como la secuencia literal \n
        -- y las comillas como \" (dos caracteres). Se cuentan y se normalizan.
        (length(text) - length(replace(text, '\n', ''))) // 2            AS n_literal_newlines,
        trim(regexp_replace(
            replace(replace(replace(text, '\n', ' '), chr(10), ' '), '\"', '"'),
            '\s+', ' ', 'g'))                                            AS text_clean
    FROM reviews_raw
)
SELECT
    *,
    length(text_clean)                                                   AS n_chars,
    len(regexp_extract_all(text_clean, '\S+'))                           AS n_words,
    length(text_clean) - length(replace(text_clean, '!', ''))            AS n_excl,
    length(regexp_replace(text_clean, '[^A-Z]', '', 'g'))                AS n_upper,
    length(regexp_replace(text_clean, '[^A-Za-z]', '', 'g'))             AS n_letters,
    length(text_clean) = 0                                               AS is_empty
FROM base;
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sample", type=int, default=None,
                        help="Filas por split (muestra aleatoria repetible, semilla fija). Sin valor: todo.")
    args = parser.parse_args()

    missing = [s for s in SPLITS if not list(RAW_DIR.glob(f"{s}-*.parquet"))]
    if missing:
        sys.exit(f"ERROR: faltan los Parquet de {missing} en data/raw/. Ejecuta antes: uv run scripts/download.py")

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    if DB_PATH.exists():
        DB_PATH.unlink()
    con = duckdb.connect(str(DB_PATH))

    parts = []
    for split in SPLITS:
        pattern = (RAW_DIR / f"{split}-*.parquet").as_posix()
        src = f"SELECT '{split}' AS split, row_number() OVER () AS row_id, label, text FROM read_parquet('{pattern}')"
        if args.sample:
            src = f"SELECT * FROM ({src}) USING SAMPLE reservoir({args.sample} ROWS) REPEATABLE ({SEED})"
        parts.append(src)
    con.execute("CREATE TABLE reviews_raw AS " + " UNION ALL ".join(f"({p})" for p in parts))
    con.execute(METRICS_SQL)

    # Cuadre de totales: lo que hay en los Parquet frente a lo que ha entrado en cada tabla.
    rows = []
    for split in SPLITS:
        pattern = (RAW_DIR / f"{split}-*.parquet").as_posix()
        in_parquet = con.execute(f"SELECT count(*) FROM read_parquet('{pattern}')").fetchone()[0]
        in_raw = con.execute("SELECT count(*) FROM reviews_raw WHERE split = ?", [split]).fetchone()[0]
        in_reviews = con.execute("SELECT count(*) FROM reviews WHERE split = ?", [split]).fetchone()[0]
        rows.append({"split": split, "rows_parquet": in_parquet, "rows_reviews_raw": in_raw,
                     "rows_reviews": in_reviews, "sample_per_split": args.sample or "completo"})
        if in_raw != in_reviews or (not args.sample and in_parquet != in_raw):
            sys.exit(f"ERROR: los totales no cuadran en {split}: {rows[-1]}")
    con.close()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_DIR / "prepare_summary.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    for r in rows:
        print(f"{r['split']}: {r['rows_reviews']} filas en reviews (Parquet: {r['rows_parquet']})")
    print(f"Base de datos lista: {DB_PATH.relative_to(DB_PATH.parent.parent)}")
    print("Siguiente paso: uv run scripts/run_queries.py")


if __name__ == "__main__":
    main()
