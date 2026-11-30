"""Descarga los ficheros Parquet de Yelp/yelp_review_full desde Hugging Face a data/raw/.

Uso:
    uv run scripts/download.py                  # última versión del dataset
    uv run scripts/download.py --revision <sha> # versión exacta (la que figura en results/download_manifest.csv)

Guarda en results/download_manifest.csv qué ficheros y qué versión (commit) se descargaron,
para que otra persona pueda bajar exactamente los mismos datos.
"""

import argparse
import csv
import shutil
import sys
from pathlib import Path

from huggingface_hub import HfApi, hf_hub_download

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import HF_REPO, RAW_DIR, RESULTS_DIR, SPLITS  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--revision", default=None, help="Commit del dataset en Hugging Face (por defecto, el último)")
    args = parser.parse_args()

    api = HfApi()
    info = api.dataset_info(HF_REPO, revision=args.revision)
    revision = info.sha
    files = [f for f in api.list_repo_files(HF_REPO, repo_type="dataset", revision=revision) if f.endswith(".parquet")]

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    manifest = []
    for split in SPLITS:
        split_files = sorted(f for f in files if Path(f).name.startswith(split))
        if not split_files:
            sys.exit(f"ERROR: no hay ficheros Parquet para el split '{split}' en {HF_REPO}@{revision}. Ficheros: {files}")
        for i, remote in enumerate(split_files):
            local = RAW_DIR / f"{split}-{i:05d}.parquet"
            print(f"Descargando {remote} -> {local.relative_to(RAW_DIR.parent.parent)}")
            cached = hf_hub_download(HF_REPO, remote, repo_type="dataset", revision=revision)
            shutil.copyfile(cached, local)
            manifest.append({"split": split, "remote_file": remote, "local_file": local.name,
                             "bytes": local.stat().st_size, "revision": revision})

    with open(RESULTS_DIR / "download_manifest.csv", "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(manifest[0]))
        writer.writeheader()
        writer.writerows(manifest)

    print(f"\nListo: {len(manifest)} ficheros de {HF_REPO} (revisión {revision[:10]}).")
    print("Siguiente paso: uv run scripts/prepare.py")


if __name__ == "__main__":
    main()
