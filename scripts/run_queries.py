"""Ejecuta todas las consultas de queries/ (en orden) y guarda cada resultado en results/<nombre>.csv.

Uso:
    uv run scripts/run_queries.py           # todas
    uv run scripts/run_queries.py 03 05     # solo las que empiezan por esos prefijos

La base de datos se abre en SOLO LECTURA: las consultas no pueden modificar los datos.
"""

import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DB_PATH, QUERIES_DIR, RESULTS_DIR  # noqa: E402


def main() -> None:
    if not DB_PATH.exists():
        sys.exit("ERROR: no existe data/yelp.duckdb. Ejecuta antes: uv run scripts/prepare.py")

    prefixes = sys.argv[1:]
    sql_files = sorted(p for p in QUERIES_DIR.glob("*.sql") if not prefixes or p.name.startswith(tuple(prefixes)))
    if not sql_files:
        sys.exit(f"ERROR: no hay consultas que coincidan con {prefixes}")

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(DB_PATH), read_only=True)
    for sql_file in sql_files:
        df = con.execute(sql_file.read_text(encoding="utf-8")).df()
        out = RESULTS_DIR / f"{sql_file.stem}.csv"
        df.to_csv(out, index=False)
        print(f"\n=== {sql_file.name} -> results/{out.name} ({len(df)} filas)")
        print(df.to_string(index=False))
    con.close()
    print("\nSiguiente paso: uv run scripts/verify.py")


if __name__ == "__main__":
    main()
