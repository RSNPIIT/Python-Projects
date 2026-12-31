import ast
import sys
from pathlib import Path

IGNORE_DIRS = {".git", "__pycache__", "venv", ".venv", "env", "node_modules"}

def validate_directory(root_dir="."):
    root = Path(root_dir)
    checked = 0
    errors = []

    for path in root.rglob("*.py"):
        if any(part in IGNORE_DIRS for part in path.parts):
            continue

        checked += 1
        try:
            source = path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(path))
        except SyntaxError as e:
            errors.append(f"[FAIL] {path} (Line {e.lineno}): {e.msg}")
        except Exception as e:
            errors.append(f"[ERROR] {path}: {e}")

    print(f"L1 Syntax Check Complete: {checked} Python file(s) scanned.")

    if errors:
        print("\nSyntax errors found:")
        for err in errors:
            print(f"  {err}")
        sys.exit(1)
    else:
        print("[PASS] All files have valid Python syntax.")
        sys.exit(0)

if __name__ == "__main__":
    validate_directory()

