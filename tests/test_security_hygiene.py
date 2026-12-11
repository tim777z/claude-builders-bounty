"""Static checks for security/governance artifacts.

These tests verify that trust signals and packaging hygiene files exist and
contain the expected controls. They are static to keep the suite fast and
network-free.
"""

from __future__ import annotations

import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _read(name: str) -> str:
    return (REPO_ROOT / name).read_text(encoding="utf-8")


class SecurityHygieneTests(unittest.TestCase):
    def test_security_policy_exists_with_reporting_guidance(self) -> None:
        policy = _read("SECURITY.md")
        for token in (
            "Reporting a vulnerability",
            "Do not open a public issue",
            "shell=False",
            "1 MiB",
            "dependency auditing",
        ):
            with self.subTest(token=token):
                self.assertIn(token, policy)

    def test_env_example_documents_only_non_secret_options(self) -> None:
        # The Compose entry points consume release metadata; document it as a
        # value-less, non-secret key set so a reader can see exactly which
        # variables Compose understands without needing a populated env file.
        example = _read(".env.example")
        assignments: dict[str, str] = {}
        for line in example.splitlines():
            stripped = line.strip()
            if stripped and not stripped.startswith("#") and "=" in stripped:
                key, _, value = stripped.partition("=")
                assignments[key] = value
        self.assertEqual(
            assignments,
            {"RELEASE_VERSION": "", "RELEASE_DATE": ""},
            ".env.example must only declare the non-secret release keys, with empty values",
        )

    def test_gitattributes_normalizes_text_files(self) -> None:
        attrs = _read(".gitattributes")
        for token in ("* text=auto eol=lf", "*.py text diff=python", "*.lock text"):
            with self.subTest(token=token):
                self.assertIn(token, attrs)

    def test_py_typed_marker_is_packaged(self) -> None:
        self.assertTrue((REPO_ROOT / "changelog_skill" / "py.typed").exists())
        config = _read("pyproject.toml")
        self.assertIn("[tool.setuptools.package-data]", config)
        self.assertIn('changelog_skill = ["py.typed"]', config)


if __name__ == "__main__":
    unittest.main()
