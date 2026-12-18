"""Generate the portfolio's synthetic CPIM data from a committed Python snapshot."""

import argparse
import csv
import hashlib
import io
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile
import tempfile

REPOSITORY = "https://github.com/cdnia/child_protection_information_management"
REFERENCE_COMMIT = "73ef3373c8e0949d6e09c0c1e02688eb819ebb08"
ORIGINS = {
    REPOSITORY,
    REPOSITORY + ".git",
    "git@github.com:cdnia/child_protection_information_management.git",
    "ssh://git@github.com/cdnia/child_protection_information_management.git",
}
COLUMNS = (
    "reporting_period",
    "area_code",
    "activity_code",
    "indicator_code",
    "total_value",
)
PERIOD = "2025-03"
AREAS = ("ZONE_A", "ZONE_B", "ZONE_C")
ACTIVITIES = ("ACT_COMMUNITY_AWARENESS", "ACT_GROUP_PSYCHOSOCIAL")
INDICATORS = ("IND_PARTICIPATIONS", "IND_SESSIONS_HELD")
EXPECTED_KEYS = set(itertools.product((PERIOD,), AREAS, ACTIVITIES, INDICATORS))
MAX_SAFE = 2**53 - 1
PORTFOLIO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = PORTFOLIO_ROOT / "assets" / "data" / "cpim_demo.json"


def convert_csv(payload: bytes, commit: str) -> bytes:
    """Validate the v1 scenario and serialize a deterministic JSON artifact."""
    if not re.fullmatch(r"[0-9a-f]{40}", commit):
        raise ValueError("Identifiant Git invalide.")
    reader = csv.reader(io.StringIO(payload.decode("utf-8"), newline=""), strict=True)
    if tuple(next(reader, [])) != COLUMNS:
        raise ValueError("En-tête CSV invalide.")

    rows = {}
    totals = dict.fromkeys(INDICATORS, 0)
    zones = dict.fromkeys(AREAS, 0)
    for cells in reader:
        if len(cells) != len(COLUMNS):
            raise ValueError("Nombre de colonnes invalide.")
        key = tuple(cells[:4])
        if key not in EXPECTED_KEYS:
            raise ValueError("Période ou code non autorisé pour le scénario v1.")
        if key in rows:
            raise ValueError("Clé de consolidation en double.")
        raw_value = cells[4]
        if not re.fullmatch(r"0|[1-9][0-9]{0,15}", raw_value):
            raise ValueError("Le total doit être un entier positif ou nul, écrit en chiffres de 0 à 9 (16 chiffres au maximum, sans zéro initial sauf pour 0).")
        value = int(raw_value)
        if value > MAX_SAFE:
            raise ValueError("Le total dépasse la valeur maximale autorisée (9 007 199 254 740 991).")
        rows[key] = dict(zip(COLUMNS, (*key, value), strict=True))
        totals[key[3]] += value
        if key[3] == "IND_PARTICIPATIONS":
            zones[key[1]] += value

    if rows.keys() != EXPECTED_KEYS:
        raise ValueError("Certaines lignes attendues du scénario v1 sont manquantes.")
    if any(total > MAX_SAFE for total in totals.values()):
        raise ValueError("La somme par indicateur dépasse la valeur maximale autorisée (9 007 199 254 740 991).")
    scale = max(100, ((max(zones.values()) + 99) // 100) * 100)
    if scale > MAX_SAFE:
        raise ValueError("Échelle du graphique supérieure à la valeur maximale autorisée (9 007 199 254 740 991).")

    document = {
        "schema_version": 1,
        "data_kind": "synthetic",
        "source": {
            "repository": REPOSITORY,
            "commit": commit,
            "csv_sha256": hashlib.sha256(payload).hexdigest(),
        },
        "rows": [rows[key] for key in sorted(rows)],
    }
    return (json.dumps(document, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.rstrip("\n")


def verify_repository(repo: Path) -> str:
    """Accept only the clean repository at the synthetic reference revision."""
    if Path(git(repo, "rev-parse", "--show-toplevel")).resolve() != repo.resolve():
        raise ValueError("Indiquez le chemin vers la racine du dépôt Python.")
    if git(repo, "remote", "get-url", "origin") not in ORIGINS:
        raise ValueError("L'URL du dépôt distant origin ne correspond pas à celle attendue.")
    commit = git(repo, "rev-parse", "--verify", "HEAD")
    if commit != REFERENCE_COMMIT:
        raise ValueError("Le commit Python de référence est requis.")
    if git(
        repo, "status", "--porcelain", "--untracked-files=all",
        "--ignore-submodules=none",
    ):
        raise ValueError("Le dépôt Python contient des modifications locales ou des fichiers non suivis.")
    return commit


def generate(repo: Path) -> bytes:
    """Run the real engine from a temporary archive of the verified commit."""
    if sys.version_info[:2] != (3, 13):
        raise ValueError("Python 3.13 est requis par le moteur.")
    repo = repo.resolve(strict=True)
    commit = verify_repository(repo)
    with tempfile.TemporaryDirectory(prefix="cpim-export-") as tmp:
        work = Path(tmp)
        archive = work / "source.tar"
        snapshot = work / "source"
        snapshot.mkdir()
        subprocess.run(
            [
                "git", "--no-replace-objects", "-C", str(repo), "archive",
                "--format=tar", "--output", str(archive), commit, "src", "data",
            ],
            check=True,
            capture_output=True,
        )
        with tarfile.open(archive, "r:") as source:
            if any(not (m.isfile() or m.isdir()) for m in source.getmembers()):
                raise ValueError("L'archive des sources contient un type de fichier non autorisé.")
            source.extractall(snapshot, filter="data")
        export = work / "consolidated.csv"
        bootstrap = (
            "import runpy, sys; "
            "sys.path.insert(0, sys.argv.pop(1)); "
            "runpy.run_module('child_protection_information_management', run_name='__main__')"
        )
        subprocess.run(
            [
                sys.executable, "-I", "-S", "-B", "-c", bootstrap,
                str(snapshot / "src"), "consolidate", "--project-root", str(snapshot),
                "--output", str(export),
            ],
            cwd=snapshot,
            check=True,
        )
        result = convert_csv(export.read_bytes(), commit)
        if verify_repository(repo) != commit:
            raise ValueError("Le dépôt Python a changé pendant la génération.")
        return result


def publish(payload: bytes, output: Path) -> bool:
    """Create a complete file without replacing existing content; identical is a no-op."""
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.is_symlink():
        raise ValueError("Le fichier de destination ne doit pas être un lien symbolique.")
    if output.exists():
        if output.is_file() and output.read_bytes() == payload:
            return False
        raise FileExistsError("La destination existe déjà et ne correspond pas au fichier JSON attendu. Aucun remplacement effectué.")
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=output.parent, prefix=".cpim-", delete=False
        ) as file:
            temporary = Path(file.name)
            file.write(payload)
            file.flush()
            os.fsync(file.fileno())
        os.link(temporary, output)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Générer les données fictives du portfolio à partir du dépôt Python de référence."
    )
    parser.add_argument(
        "--python-repo", type=Path, required=True,
        help="Racine du dépôt Python de référence",
    )
    args = parser.parse_args()
    try:
        payload = generate(args.python_repo)
        # Refuse a redirected output directory; keep the artifact inside the portfolio.
        if OUTPUT.parent.resolve() != OUTPUT.parent:
            raise ValueError("Le chemin du répertoire de destination passe par un lien symbolique.")
        created = publish(payload, OUTPUT)
    except (
        OSError, ValueError, csv.Error, tarfile.TarError,
        subprocess.CalledProcessError,
    ) as error:
        print(f"Échec de la génération : {error}", file=sys.stderr)
        return 1
    print(f"Fichier JSON {'créé' if created else 'inchangé (contenu identique)'} : {OUTPUT.relative_to(PORTFOLIO_ROOT)}")
    print(f"Empreinte SHA-256 du JSON : {hashlib.sha256(payload).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
