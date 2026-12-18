"""Tests for the synthetic portfolio data generator."""

import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from scripts import generate_cpim_demo as generator

VALUES = (220, 8, 75, 5, 180, 6, 45, 3, 100, 4, 32, 2)
REFERENCE_ROWS = [
    list(key) + [str(value)]
    for key, value in zip(sorted(generator.EXPECTED_KEYS), VALUES, strict=True)
]


def csv_bytes(rows=REFERENCE_ROWS):
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(generator.COLUMNS)
    writer.writerows(rows)
    return stream.getvalue().encode("utf-8")


class ConversionTests(unittest.TestCase):
    def test_reference_matches_documented_contract(self):
        payload = csv_bytes()
        self.assertEqual(len(payload), 785)
        self.assertEqual(
            hashlib.sha256(payload).hexdigest(),
            "6e53899e0e08d1c4ca1952110b7cd05848f4bd2eef3122ec03b48ad8be801ea6",
        )
        actual = generator.convert_csv(payload, generator.REFERENCE_COMMIT)
        path = generator.PORTFOLIO_ROOT / "docs" / "portfolio_data_contract.md"
        doc = path.read_text(encoding="utf-8")
        example = doc.split("```json\n", 1)[1].split("\n```", 1)[0]
        self.assertEqual(actual, (example + "\n").encode("utf-8"))
        self.assertEqual(json.loads(actual)["rows"][0]["total_value"], 220)

    def test_deterministic_bytes(self):
        payload = csv_bytes()
        self.assertEqual(
            generator.convert_csv(payload, generator.REFERENCE_COMMIT),
            generator.convert_csv(payload, generator.REFERENCE_COMMIT),
        )

    def test_rows_sorted_and_hash_tracks_input_bytes(self):
        payload = csv_bytes(list(reversed(REFERENCE_ROWS)))
        data = json.loads(generator.convert_csv(payload, generator.REFERENCE_COMMIT))
        self.assertEqual([row["total_value"] for row in data["rows"]], list(VALUES))
        self.assertEqual(data["source"]["csv_sha256"], hashlib.sha256(payload).hexdigest())

    def test_zero_is_valid(self):
        rows = [row[:4] + ["0"] for row in REFERENCE_ROWS]
        data = json.loads(generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT))
        self.assertEqual(len(data["rows"]), 12)
        self.assertTrue(all(row["total_value"] == 0 for row in data["rows"]))

    def test_bad_header_and_encoding(self):
        for payload in (
            b"", b"\xff", b"\xef\xbb\xbf" + csv_bytes(),
            csv_bytes().replace(b"total_value", b"total", 1),
        ):
            with self.subTest(payload=payload[:30]), self.assertRaises(ValueError):
                generator.convert_csv(payload, generator.REFERENCE_COMMIT)

    def test_missing_duplicate_and_malformed_rows(self):
        variants = (
            REFERENCE_ROWS[:-1],
            REFERENCE_ROWS + [REFERENCE_ROWS[0]],
            [REFERENCE_ROWS[0][:-1]] + REFERENCE_ROWS[1:],
            [REFERENCE_ROWS[0] + ["extra"]] + REFERENCE_ROWS[1:],
        )
        for rows in variants:
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT)

    def test_invalid_codes(self):
        for index in range(4):
            rows = [row.copy() for row in REFERENCE_ROWS]
            rows[0][index] = "UNKNOWN"
            with self.subTest(index=index), self.assertRaises(ValueError):
                generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT)

    def test_invalid_totals(self):
        for value in (
            "", "null", "true", "-1", "1.0", "1e2", " 1", "+1", "01", "９",
            str(generator.MAX_SAFE + 1),
        ):
            rows = [row.copy() for row in REFERENCE_ROWS]
            rows[0][-1] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT)

    def test_indicator_sum_overflow(self):
        rows = [row[:4] + ["0"] for row in REFERENCE_ROWS]
        rows[0][-1] = str(generator.MAX_SAFE)
        rows[2][-1] = "1"
        with self.assertRaisesRegex(ValueError, "somme par indicateur"):
            generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT)

    def test_scale_overflow(self):
        rows = [row[:4] + ["0"] for row in REFERENCE_ROWS]
        rows[0][-1] = str(generator.MAX_SAFE)
        with self.assertRaisesRegex(ValueError, "Échelle"):
            generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT)

    def test_maximum_safe_session_total(self):
        rows = [row[:4] + ["0"] for row in REFERENCE_ROWS]
        rows[1][-1] = str(generator.MAX_SAFE)
        data = json.loads(generator.convert_csv(csv_bytes(rows), generator.REFERENCE_COMMIT))
        self.assertEqual(data["rows"][1]["total_value"], generator.MAX_SAFE)

    def test_invalid_commit(self):
        for commit in ("123", "A" * 40, "g" * 40):
            with self.subTest(commit=commit), self.assertRaises(ValueError):
                generator.convert_csv(csv_bytes(), commit)

    def test_invalid_csv_quoting(self):
        with self.assertRaises(csv.Error):
            generator.convert_csv(csv_bytes() + b'"unterminated', generator.REFERENCE_COMMIT)


class PublicationTests(unittest.TestCase):
    def test_create_identical_and_refuse_different(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "data" / "example.json"
            self.assertTrue(generator.publish(b"first\n", output))
            self.assertFalse(generator.publish(b"first\n", output))
            with self.assertRaises(FileExistsError):
                generator.publish(b"different\n", output)
            self.assertEqual(output.read_bytes(), b"first\n")
            self.assertEqual(list(output.parent.iterdir()), [output])

    def test_refuse_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "example.json"
            target = Path(tmp) / "target"
            output.symlink_to(target)
            with self.assertRaises(ValueError):
                generator.publish(b"data", output)
            self.assertFalse(target.exists())

    def test_failed_link_cleans_temporary_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "example.json"
            with patch.object(generator.os, "link", side_effect=OSError("publication failure")):
                with self.assertRaises(OSError):
                    generator.publish(b"data", output)
            self.assertEqual(list(Path(tmp).iterdir()), [])


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.repo = Path(temporary.name)
        self.run_git("init", "-q")
        self.run_git("remote", "add", "origin", generator.REPOSITORY + ".git")
        source = self.repo / "src" / "child_protection_information_management"
        source.mkdir(parents=True)
        (self.repo / "data").mkdir()
        (self.repo / "data" / "fixture.csv").write_bytes(csv_bytes())
        (source / "__init__.py").write_text("", encoding="utf-8")
        # This isolated fixture exercises the archive and subprocess boundary,
        # not the business rules of the actual CPIM engine.
        (source / "__main__.py").write_text(
            "import argparse\nfrom pathlib import Path\n"
            "parser = argparse.ArgumentParser()\n"
            "parser.add_argument('command', choices=['consolidate'])\n"
            "parser.add_argument('--project-root', type=Path, required=True)\n"
            "parser.add_argument('--output', type=Path, required=True)\n"
            "args = parser.parse_args()\n"
            "args.output.write_bytes((args.project_root / 'data' / 'fixture.csv').read_bytes())\n",
            encoding="utf-8",
        )
        self.run_git("add", "src", "data")
        self.run_git(
            "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
            "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
            "commit", "-qm", "fixture",
        )
        self.commit = self.run_git("rev-parse", "HEAD")
        reference = patch.object(generator, "REFERENCE_COMMIT", self.commit)
        reference.start()
        self.addCleanup(reference.stop)

    def run_git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.repo), *args],
            check=True, capture_output=True, text=True,
        ).stdout.strip()

    def test_snapshot_generation(self):
        self.assertEqual(
            generator.generate(self.repo), generator.convert_csv(csv_bytes(), self.commit)
        )
        self.assertEqual(self.run_git("status", "--porcelain"), "")

    def test_dirty_repository_refused(self):
        (self.repo / "data" / "fixture.csv").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "modifications locales ou des fichiers non suivis"):
            generator.generate(self.repo)

    def test_untracked_file_refused(self):
        (self.repo / "untracked").touch()
        with self.assertRaisesRegex(ValueError, "modifications locales ou des fichiers non suivis"):
            generator.verify_repository(self.repo)

    def test_wrong_origin_refused(self):
        self.run_git("remote", "set-url", "origin", "https://example.invalid/repo.git")
        with self.assertRaisesRegex(ValueError, "dépôt distant origin"):
            generator.verify_repository(self.repo)

    def test_wrong_commit_refused(self):
        with patch.object(generator, "REFERENCE_COMMIT", "0" * 40):
            with self.assertRaisesRegex(ValueError, "commit"):
                generator.verify_repository(self.repo)

    def test_nested_root_refused(self):
        with self.assertRaisesRegex(ValueError, "racine"):
            generator.verify_repository(self.repo / "src")


if __name__ == "__main__":
    unittest.main()
