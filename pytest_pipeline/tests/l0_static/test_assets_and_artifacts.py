"""L0 Static Gate: JSON/YAML configs, native C++ artifacts, Blender assets, and PDF outputs."""

from __future__ import annotations

import ctypes
import json
from pathlib import Path

import pytest
import yaml
from pypdf import PdfReader

pytestmark = [pytest.mark.l0, pytest.mark.project_workspace]

EXCLUDED_PARTS = {"venv", ".git", "__pycache__", ".pytest_cache", "node_modules", "media"}


def test_all_json_files_valid(workspace_root: Path) -> None:
    errors: list[str] = []
    for path in sorted(workspace_root.rglob("*.json")):
        if set(path.relative_to(workspace_root).parts) & EXCLUDED_PARTS:
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{path.relative_to(workspace_root)}: {exc}")
    assert not errors, "Invalid JSON files:\n" + "\n".join(errors)


def test_all_yaml_files_valid(workspace_root: Path) -> None:
    errors: list[str] = []
    for ext in ("*.yaml", "*.yml"):
        for path in sorted(workspace_root.rglob(ext)):
            if set(path.relative_to(workspace_root).parts) & EXCLUDED_PARTS:
                continue
            try:
                yaml.safe_load(path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"{path.relative_to(workspace_root)}: {exc}")
    assert not errors, "Invalid YAML files:\n" + "\n".join(errors)


@pytest.mark.native_cpp
def test_subway_surfers_dylib_loadable(workspace_root: Path) -> None:
    dylib = workspace_root / "subway_surfers" / "cpp_core" / "libsurfer_engine.dylib"
    assert dylib.exists(), f"Compiled C++ library missing: {dylib}"
    assert dylib.stat().st_size > 10_000
    lib = ctypes.CDLL(str(dylib))
    assert hasattr(lib, "engine_create") and hasattr(lib, "engine_step") and hasattr(lib, "engine_destroy")


def test_blender_artifacts_present_and_nonempty(workspace_root: Path) -> None:
    flag = workspace_root / "blender_work" / "ramrup_flag.png"
    blend = workspace_root / "blender_work" / "ramrup_nagar.blend"
    assert flag.exists() and flag.stat().st_size > 10_000
    assert blend.exists() and blend.stat().st_size > 50_000
    # Verify PNG magic bytes
    assert flag.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_research_paper_pdf_and_figures_integrity(workspace_root: Path) -> None:
    paper_dir = workspace_root / "reaserch_paper"
    pdf_path = paper_dir / "Redefining_Tractability_BQP_P_vs_NP_IEEE.pdf"
    assert pdf_path.exists() and pdf_path.stat().st_size > 100_000
    reader = PdfReader(str(pdf_path))
    assert len(reader.pages) >= 24, f"Expected >=24 pages, got {len(reader.pages)}"

    figs = list((paper_dir / "figures").glob("*.png"))
    assert len(figs) >= 15, f"Expected >=15 figure PNGs, found {len(figs)}"
    for fig in figs:
        assert fig.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n", f"Corrupt PNG: {fig.name}"
