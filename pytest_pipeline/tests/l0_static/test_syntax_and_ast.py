"""L0 Static Gate: Syntax, AST hygiene, conflict markers, and secret scanning across workspace."""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

pytestmark = [pytest.mark.l0, pytest.mark.project_workspace]

EXCLUDED_PARTS = {
    "venv",
    ".git",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "media",
    ".mypy_cache",
    ".ruff_cache",
}

SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
]


def _iter_workspace_python_files(workspace_root: Path) -> list[Path]:
    files: list[Path] = []
    for path in sorted(workspace_root.rglob("*.py")):
        rel_parts = set(path.relative_to(workspace_root).parts)
        if rel_parts & EXCLUDED_PARTS:
            continue
        files.append(path)
    return files


def test_workspace_has_python_sources(workspace_root: Path) -> None:
    py_files = _iter_workspace_python_files(workspace_root)
    assert len(py_files) >= 50, f"Expected substantial workspace, found only {len(py_files)} .py files"


def test_all_python_files_compile_cleanly(workspace_root: Path) -> None:
    """Every Python source file in the workspace must decode as UTF-8 and parse via AST."""
    errors: list[str] = []
    for py_file in _iter_workspace_python_files(workspace_root):
        try:
            src = py_file.read_text(encoding="utf-8")
            ast.parse(src, filename=str(py_file))
        except Exception as exc:
            errors.append(f"{py_file.relative_to(workspace_root)}: {type(exc).__name__}: {exc}")
    assert not errors, "Syntax/encoding failures detected:\n" + "\n".join(errors)


def test_no_unresolved_git_merge_markers(workspace_root: Path) -> None:
    """Ensure no Python file contains unresolved Git merge conflict markers."""
    offenders: list[str] = []
    marker_re = re.compile(r"^(<{7} |>{7} )", re.MULTILINE)
    for py_file in _iter_workspace_python_files(workspace_root):
        # Skip this test file itself
        if py_file.resolve() == Path(__file__).resolve():
            continue
        text = py_file.read_text(encoding="utf-8", errors="ignore")
        if marker_re.search(text):
            offenders.append(str(py_file.relative_to(workspace_root)))
    assert not offenders, f"Merge conflict markers found in: {offenders}"


def test_no_hardcoded_high_risk_secrets(workspace_root: Path) -> None:
    """Basic L0 static security check against leaked cloud keys or private keys."""
    hits: list[str] = []
    for py_file in _iter_workspace_python_files(workspace_root):
        if py_file.resolve() == Path(__file__).resolve():
            continue
        text = py_file.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            if pat.search(text):
                hits.append(f"{py_file.relative_to(workspace_root)} matched {pat.pattern}")
    assert not hits, "Potential hardcoded secrets detected:\n" + "\n".join(hits)


def test_blender_scripts_contain_required_bilingual_landmarks(workspace_root: Path) -> None:
    """Verify Ramrup Nagar & basic_shop Blender scripts remain intact and complete."""
    city_script = workspace_root / "blender_work" / "ramrup_nagar_city.py"
    shop_script = workspace_root / "blender_work" / "basic_shop.py"
    assert city_script.exists() and shop_script.exists()

    city_src = city_script.read_text(encoding="utf-8")
    for token in ("Welcome to Ramrup Nagar", "রামরূপ নগরে স্বাগতম", "Jay Ram", "জয় রাম", "ramrup_flag.png"):
        assert token in city_src, f"Missing expected landmark token in ramrup_nagar_city.py: {token}"

    shop_src = shop_script.read_text(encoding="utf-8")
    for token in ("Ramrup Satpati Market", "রামরূপ সাতপতি বাজার", "Rএস", "ShopCamera", "BLENDER_EEVEE"):
        assert token in shop_src, f"Missing expected component in basic_shop.py: {token}"
