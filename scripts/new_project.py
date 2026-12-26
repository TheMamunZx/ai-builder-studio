#!/usr/bin/env python3
"""Create a starter AI Builder Studio project workspace with verified templates."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / ".claude" / "skills" / "ai-builder-studio" / "templates"

DOCS_TEMPLATES = (
    "project-brief.yaml",
    "decision-log.md",
    "delivery-report.md",
    "provider-matrix.md",
)
TEST_TEMPLATES = ("eval-cases.jsonl",)

UNSAFE_CHARS_RE = re.compile(r'[\x00-\x1f<>:"/\\|?*]')
WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}


def validate_project_name(name: str) -> str | None:
    """Return an error message if name is unsafe on Windows or POSIX, else None."""
    if not name or not name.strip():
        return "project name must not be empty or whitespace"
    if name in (".", "..") or ".." in Path(name).parts:
        return "project name must not contain path traversal ('..')"
    if "/" in name or "\\" in name:
        return "project name must not contain path separators"
    if Path(name).is_absolute() or re.match(r"^[A-Za-z]:", name):
        return "project name must not be an absolute or drive-prefixed path"
    if UNSAFE_CHARS_RE.search(name):
        return "project name contains characters unsafe on Windows or POSIX"
    if name.endswith((" ", ".")):
        return "project name must not end with a space or period"
    stem = name.split(".", 1)[0].upper()
    if stem in WINDOWS_RESERVED_NAMES:
        return f"project name {name!r} is a reserved Windows device name"
    return None


def copy_lf(src: Path, dst: Path) -> None:
    """Copy a UTF-8 text template preserving LF line endings."""
    text = src.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")
    dst.write_bytes(text.encode("utf-8"))


def scaffold_project(name: str, output_dir: Path) -> Path:
    base = output_dir.resolve()
    target = (base / name).resolve()
    if target.parent != base:
        raise ValueError("Resolved target path escapes the output directory")
    if target.exists():
        raise FileExistsError(f"Target directory already exists: {target}")

    for tpl in (*DOCS_TEMPLATES, *TEST_TEMPLATES):
        src = TEMPLATE_DIR / tpl
        if not src.is_file():
            raise FileNotFoundError(f"Missing starter template: {src}")

    target.mkdir(parents=True, exist_ok=False)
    for d in ("docs", "src", "tests", "artifacts"):
        (target / d).mkdir()

    for tpl in DOCS_TEMPLATES:
        copy_lf(TEMPLATE_DIR / tpl, target / "docs" / tpl)
    for tpl in TEST_TEMPLATES:
        copy_lf(TEMPLATE_DIR / tpl, target / "tests" / tpl)

    readme = (
        f"# {name}\n\n"
        "Project scaffolded with `ai-builder-studio`.\n\n"
        "## Layout\n"
        "- `docs/` — `project-brief.yaml`, `provider-matrix.md`, `decision-log.md`, `delivery-report.md`\n"
        "- `src/` — application code\n"
        "- `tests/` — `eval-cases.jsonl` and automated tests\n"
        "- `artifacts/` — generated outputs and reports\n"
    )
    (target / "README.md").write_bytes(readme.encode("utf-8"))
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create an AI Builder Studio project workspace.")
    parser.add_argument("name", help="Safe single-segment project folder name")
    parser.add_argument("--output", default=".", help="Parent directory for the new project")
    args = parser.parse_args(argv)

    err = validate_project_name(args.name)
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2

    try:
        created = scaffold_project(args.name, Path(args.output))
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    print(created)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
