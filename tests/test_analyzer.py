"""Unit tests for the CODE-SCOPE static analysis engine and archive guards.

Run with:  python -m unittest discover -s tests -v
"""

from __future__ import annotations

import io
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import analyzer  # noqa: E402
from app import _safe_extract_tar  # noqa: E402


def _make_zip(path: Path, files: dict[str, str]) -> None:
    with zipfile.ZipFile(path, "w") as zf:
        for name, content in files.items():
            zf.writestr(name, content)


class ZipSafetyTests(unittest.TestCase):
    def test_rejects_zip_slip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "bad.zip"
            _make_zip(archive, {"../outside.txt": "x"})
            with self.assertRaises(ValueError):
                analyzer.safe_extract_zip(archive, root / "extracted")

    def test_rejects_sibling_prefix_escape(self) -> None:
        """`extracted2/...` shares the `extracted` prefix but is still outside it."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "bad.zip"
            _make_zip(archive, {"../extracted2/evil.py": "x = 1\n"})
            with self.assertRaises(ValueError):
                analyzer.safe_extract_zip(archive, root / "extracted")

    def test_extracts_safe_archive(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / "ok.zip"
            _make_zip(archive, {"src/main.py": "print('hi')\n"})
            dest = root / "extracted"
            analyzer.safe_extract_zip(archive, dest)
            self.assertTrue((dest / "src" / "main.py").is_file())


class TarSafetyTests(unittest.TestCase):
    def test_rejects_tar_path_traversal(self) -> None:
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            payload = b"nope"
            info = tarfile.TarInfo("../escape.txt")
            info.size = len(payload)
            tar.addfile(info, io.BytesIO(payload))
        buffer.seek(0)
        with tempfile.TemporaryDirectory() as tmp:
            with tarfile.open(fileobj=buffer, mode="r:gz") as tar:
                with self.assertRaises((ValueError, tarfile.TarError)):
                    _safe_extract_tar(tar, Path(tmp))

    def test_extracts_safe_tar(self) -> None:
        buffer = io.BytesIO()
        with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
            payload = b"print('ok')\n"
            info = tarfile.TarInfo("repo-main/main.py")
            info.size = len(payload)
            tar.addfile(info, io.BytesIO(payload))
        buffer.seek(0)
        with tempfile.TemporaryDirectory() as tmp:
            with tarfile.open(fileobj=buffer, mode="r:gz") as tar:
                _safe_extract_tar(tar, Path(tmp))
            self.assertTrue((Path(tmp) / "repo-main" / "main.py").is_file())


class CommentCountingTests(unittest.TestCase):
    def test_python_docstring_and_hash_comments(self) -> None:
        source = '"""Module docstring."""\n\n# a comment\nx = 1  # trailing\n'
        total, code, blank, comment = analyzer._count_lines(source, "Python")
        self.assertEqual((total, code, blank, comment), (4, 1, 1, 2))

    def test_multiline_c_block_comment(self) -> None:
        source = "/*\n block\n*/\nconst a = 1;\n"
        total, code, blank, comment = analyzer._count_lines(source, "JavaScript")
        self.assertEqual((total, code, blank, comment), (4, 1, 0, 3))


class TestDetectionTests(unittest.TestCase):
    def test_unrelated_names_are_not_tests(self) -> None:
        for name in ("latest.py", "contest.js", "attestation.go"):
            with self.subTest(name=name):
                self.assertFalse(analyzer._is_test_file(name))

    def test_common_test_files_are_detected(self) -> None:
        for name in ("test_app.py", "app_test.py", "app.test.js", "app.spec.ts", "UserTests.cs"):
            with self.subTest(name=name):
                self.assertTrue(analyzer._is_test_file(name))

    def test_tests_directory_is_detected(self) -> None:
        self.assertIsNotNone(analyzer.TEST_DIR_PATTERN.search("src/tests/helpers.py"))
        self.assertIsNotNone(analyzer.TEST_DIR_PATTERN.search("__tests__/app.js"))
        self.assertIsNone(analyzer.TEST_DIR_PATTERN.search("src/testing/helpers.py"))


class AnalyzeDirectoryTests(unittest.TestCase):
    def _build_project(self, root: Path) -> None:
        (root / "app").mkdir(parents=True)
        (root / "app" / "main.py").write_text(
            '"""Service module."""\n\n# entry point\ndef run():\n    return 1\n', encoding="utf-8"
        )
        (root / "tests").mkdir()
        (root / "tests" / "test_main.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
        (root / "requirements.txt").write_text("fastapi>=0.110.0\nrequests==2.31.0\n", encoding="utf-8")
        (root / "package.json").write_text('{"dependencies": {"react": "^18.0.0"}}', encoding="utf-8")
        (root / "README.md").write_text("# Demo\n", encoding="utf-8")

    def test_full_analysis_report(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            root.mkdir()
            self._build_project(root)
            report = analyzer.analyze_directory(root, "demo", "Unit Test")

            self.assertEqual(report["project_name"], "demo")
            self.assertEqual(report["source_type"], "Unit Test")
            self.assertGreater(report["summary"]["code_lines"], 0)
            self.assertGreater(report["summary"]["comment_lines"], 0)
            self.assertTrue(report["health"]["has_readme"])
            self.assertTrue(report["health"]["has_tests"])
            self.assertEqual(report["health"]["secrets_count"], 0)

            frameworks = {fw["name"] for fw in report["frameworks"]}
            self.assertIn("FastAPI", frameworks)
            self.assertIn("React", frameworks)

            dependencies = {dep["name"] for dep in report["dependencies"]}
            self.assertIn("fastapi", dependencies)
            self.assertIn("react", dependencies)

            self.assertIn(report["quality"]["grade"], {"A+", "A", "B", "C", "D"})
            self.assertTrue(0 <= report["ai_analysis"]["ai_percent"] <= 100)

    def test_latest_file_does_not_earn_test_credit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "demo"
            root.mkdir()
            (root / "latest.py").write_text("x = 1\n", encoding="utf-8")
            report = analyzer.analyze_directory(root, "demo")
            self.assertFalse(report["health"]["has_tests"])


if __name__ == "__main__":
    unittest.main()
