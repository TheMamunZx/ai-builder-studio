#!/usr/bin/env python3
"""Validate the single-master-skill package structure, parity, hygiene, links, and secrets."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
MASTER = "ai-builder-studio"
CLAUDE_SKILLS = ROOT / ".claude" / "skills"
AGENTS_SKILLS = ROOT / ".agents" / "skills"
CLAUDE_BASE = CLAUDE_SKILLS / MASTER
AGENTS_BASE = AGENTS_SKILLS / MASTER
MANIFEST_PATH = ROOT / "skill-manifest.json"

TEXT_EXTENSIONS = {
    ".md",
    ".json",
    ".jsonl",
    ".yaml",
    ".yml",
    ".py",
    ".sh",
    ".ps1",
    ".toml",
    ".txt",
}
IGNORED_PARTS = {".git", "__pycache__"}

SECRET_PATTERNS = [
    ("OpenAI/Anthropic-style key", re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
]

PLACEHOLDER_MARKERS = (
    "xxx",
    "your_",
    "your-",
    "placeholder",
    "example",
    "dummy",
    "changeme",
    "redacted",
    "<api",
    "<token",
)

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
INLINE_CODE_RE = re.compile(r"(`+)(.+?)\1")
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def normalize_bytes(data: bytes) -> bytes:
    """Normalize CRLF/CR line endings to LF for cross-platform parity hashing."""
    return data.replace(b"\r\n", b"\n").replace(b"\r", b"\n")


def sha256_normalized(path: Path) -> str:
    return hashlib.sha256(normalize_bytes(path.read_bytes())).hexdigest()


def parse_frontmatter(text: str) -> tuple[dict[str, str] | None, str | None]:
    """Parse strict minimal YAML frontmatter from SKILL.md (CRLF-safe)."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    if not lines or lines[0] != "---":
        return None, "SKILL.md must start with '---' frontmatter delimiter"
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx] == "---":
            end_idx = idx
            break
    if end_idx is None:
        return None, "SKILL.md frontmatter is missing closing '---' delimiter"

    fields: dict[str, str] = {}
    i = 1
    while i < end_idx:
        raw = lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" not in raw:
            return None, f"Invalid frontmatter line {i + 1}: {raw!r}"
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()
        if not key:
            return None, f"Empty frontmatter key on line {i + 1}"
        if val in ("|", ">", "|-", ">-", "|+", ">+"):
            block_lines: list[str] = []
            i += 1
            while i < end_idx and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                block_lines.append(lines[i].strip())
                i += 1
            fields[key] = " ".join(part for part in block_lines if part).strip()
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
            val = val[1:-1]
        fields[key] = val.strip()
        i += 1
    return fields, None


def strip_fenced_blocks(text: str) -> list[tuple[int, str]]:
    """Return (1-based line_no, line) tuples for lines outside fenced code blocks."""
    out: list[tuple[int, str]] = []
    in_fence = False
    fence_char = ""
    fence_len = 0
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    for line_no, line in enumerate(normalized.split("\n"), start=1):
        m = FENCE_RE.match(line)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len and not m.group(2).strip():
                in_fence = False
                fence_char = ""
                fence_len = 0
            continue
        if not in_fence:
            out.append((line_no, line))
    return out


def check_frontmatter(errors: list[str]) -> None:
    skill_md = CLAUDE_BASE / "SKILL.md"
    if not skill_md.is_file():
        errors.append("Missing master SKILL.md at .claude/skills/ai-builder-studio/SKILL.md")
        return
    text = skill_md.read_text(encoding="utf-8")
    fields, parse_err = parse_frontmatter(text)
    if parse_err:
        errors.append(parse_err)
        return
    assert fields is not None
    if fields.get("name") != MASTER:
        errors.append(f"SKILL.md frontmatter 'name' must be {MASTER!r}, got {fields.get('name')!r}")
    desc = fields.get("description", "")
    if not desc or not desc.strip():
        errors.append("SKILL.md frontmatter 'description' must be non-empty")


def check_single_discoverable_skill(errors: list[str]) -> int:
    count = 0
    for label, skills_root in ((".claude/skills", CLAUDE_SKILLS), (".agents/skills", AGENTS_SKILLS)):
        if not skills_root.is_dir():
            errors.append(f"Missing skills directory: {label}")
            continue
        entries = sorted(p.name for p in skills_root.iterdir() if p.is_dir())
        if entries != [MASTER]:
            errors.append(f"Expected only [{MASTER!r}] in {label}, found {entries}")
        count = len(entries)
    return count


def check_mirror_parity(errors: list[str]) -> int:
    if not CLAUDE_BASE.is_dir() or not AGENTS_BASE.is_dir():
        errors.append("Cannot check mirror parity: missing .claude or .agents master skill directory")
        return 0
    claude_files = sorted(
        p.relative_to(CLAUDE_BASE).as_posix()
        for p in CLAUDE_BASE.rglob("*")
        if p.is_file() and not (set(p.parts) & IGNORED_PARTS)
    )
    agents_files = sorted(
        p.relative_to(AGENTS_BASE).as_posix()
        for p in AGENTS_BASE.rglob("*")
        if p.is_file() and not (set(p.parts) & IGNORED_PARTS)
    )
    claude_set = set(claude_files)
    agents_set = set(agents_files)
    for extra in sorted(claude_set - agents_set):
        errors.append(f"Mirror missing file in .agents/skills/{MASTER}: {extra}")
    for extra in sorted(agents_set - claude_set):
        errors.append(f"Mirror has extra file in .agents/skills/{MASTER}: {extra}")
    for rel in sorted(claude_set & agents_set):
        h1 = sha256_normalized(CLAUDE_BASE / rel)
        h2 = sha256_normalized(AGENTS_BASE / rel)
        if h1 != h2:
            errors.append(f"Mirror SHA-256 mismatch (normalized LF): {rel}")
    return len(claude_files)


def check_structure_and_manifest(errors: list[str]) -> tuple[list[str], int]:
    for d in ("references", "scripts", "templates", "assets"):
        if not (CLAUDE_BASE / d).is_dir():
            errors.append(f"Missing directory: .claude/skills/{MASTER}/{d}")

    refs_dir = CLAUDE_BASE / "references"
    actual_modules = sorted(
        p.name
        for p in refs_dir.iterdir()
        if p.is_file() and p.suffix == ".md" and p.name != "INDEX.md"
    ) if refs_dir.is_dir() else []

    if not MANIFEST_PATH.is_file():
        errors.append("Missing skill-manifest.json")
        return actual_modules, 0

    try:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"Invalid JSON in skill-manifest.json: {exc}")
        return actual_modules, 0

    if not isinstance(manifest, dict):
        errors.append("skill-manifest.json must contain a JSON object")
        return actual_modules, 0

    version = manifest.get("version")
    if not isinstance(version, str) or not version.strip():
        errors.append("skill-manifest.json must have a non-empty string 'version'")
    if manifest.get("master_skill") != MASTER:
        errors.append(f"skill-manifest.json 'master_skill' must be {MASTER!r}, got {manifest.get('master_skill')!r}")
    if manifest.get("discoverable_skills") != 1:
        errors.append(f"skill-manifest.json 'discoverable_skills' must be 1, got {manifest.get('discoverable_skills')!r}")

    index_file = manifest.get("index_file")
    if not isinstance(index_file, str) or not index_file.strip():
        errors.append("skill-manifest.json must specify 'index_file'")
    elif not (CLAUDE_BASE / index_file).is_file():
        errors.append(f"skill-manifest.json index_file does not exist: {index_file}")

    internal_modules = manifest.get("internal_modules")
    if not isinstance(internal_modules, list) or not all(isinstance(x, str) for x in internal_modules):
        errors.append("skill-manifest.json 'internal_modules' must be a list of filenames")
        internal_modules = []
    else:
        if "INDEX.md" in internal_modules:
            errors.append("skill-manifest.json 'internal_modules' must not include INDEX.md (use 'index_file')")
        if len(internal_modules) != len(set(internal_modules)):
            errors.append("skill-manifest.json 'internal_modules' contains duplicate entries")
        if manifest.get("module_count") != len(internal_modules):
            errors.append(
                f"skill-manifest.json 'module_count' ({manifest.get('module_count')}) "
                f"!= len(internal_modules) ({len(internal_modules)})"
            )
        manifest_set = set(internal_modules)
        actual_set = set(actual_modules)
        for missing in sorted(actual_set - manifest_set):
            errors.append(f"Module in references/ missing from skill-manifest.json: {missing}")
        for extra in sorted(manifest_set - actual_set):
            errors.append(f"Module in skill-manifest.json missing from references/: {extra}")

    templates = manifest.get("templates")
    template_count = 0
    if not isinstance(templates, list) or not templates or not all(isinstance(x, str) for x in templates):
        errors.append("skill-manifest.json 'templates' must be a non-empty list of filenames")
    else:
        template_count = len(templates)
        for tpl in templates:
            if not (CLAUDE_BASE / "templates" / tpl).is_file():
                errors.append(f"Template listed in skill-manifest.json does not exist: templates/{tpl}")

    eval_path = CLAUDE_BASE / "templates" / "eval-cases.jsonl"
    if not eval_path.is_file():
        errors.append("Missing templates/eval-cases.jsonl")
    else:
        raw_lines = [ln for ln in eval_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not raw_lines:
            errors.append("templates/eval-cases.jsonl must be non-empty")
        for idx, line in enumerate(raw_lines, start=1):
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as exc:
                errors.append(f"templates/eval-cases.jsonl line {idx} is invalid JSON: {exc}")
                continue
            if not isinstance(obj, dict):
                errors.append(f"templates/eval-cases.jsonl line {idx} must be a JSON object")

    return actual_modules, template_count


def check_playbook_hygiene(modules: list[str], errors: list[str]) -> None:
    valid_stems = {Path(m).stem for m in modules}
    refs_dir = CLAUDE_BASE / "references"
    for filename in modules:
        path = refs_dir / filename
        text = path.read_text(encoding="utf-8")
        outside_lines = strip_fenced_blocks(text)
        h1_lines = [line_no for line_no, line in outside_lines if re.match(r"^# ", line)]
        if len(h1_lines) > 1:
            errors.append(f"Playbook has {len(h1_lines)} top-level '# ' headings (expected 1): references/{filename}")
        elif len(h1_lines) == 0:
            errors.append(f"Playbook is missing top-level '# ' heading: references/{filename}")

        if any(re.match(r"^##\s+Operating rules\s*$", line, re.IGNORECASE) for _, line in outside_lines):
            errors.append(f"Playbook contains prohibited '## Operating rules' section: references/{filename}")

        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        m = re.search(r"(?ms)^##\s+Handoffs and collaboration\s*\n(.*?)(?=^##\s+|\Z)", normalized)
        if m:
            handoff_body = m.group(1)
            for ref in re.findall(r"`([a-z0-9-]+)`", handoff_body):
                if ref not in valid_stems:
                    errors.append(
                        f"Playbook references unknown module `{ref}` in '## Handoffs and collaboration': references/{filename}"
                    )


def check_markdown_links(errors: list[str]) -> int:
    checked = 0
    for md_path in sorted(ROOT.rglob("*.md")):
        if set(md_path.parts) & IGNORED_PARTS:
            continue
        try:
            text = md_path.read_text(encoding="utf-8")
        except OSError as exc:
            errors.append(f"Could not read {md_path.relative_to(ROOT).as_posix()}: {exc}")
            continue
        for line_no, line in strip_fenced_blocks(text):
            cleaned = INLINE_CODE_RE.sub("", line)
            for match in MD_LINK_RE.finditer(cleaned):
                raw_target = match.group(1).strip()
                # Drop optional markdown link title: path "title"
                if " " in raw_target and not raw_target.startswith("<"):
                    raw_target = raw_target.split(None, 1)[0]
                if raw_target.startswith("<") and raw_target.endswith(">"):
                    raw_target = raw_target[1:-1].strip()
                lower = raw_target.lower()
                if (
                    not raw_target
                    or raw_target.startswith("#")
                    or lower.startswith("http://")
                    or lower.startswith("https://")
                    or lower.startswith("mailto:")
                    or lower.startswith("tel:")
                    or lower.startswith("data:")
                ):
                    continue
                target_path = raw_target.split("#", 1)[0].split("?", 1)[0]
                target_path = unquote(target_path)
                if not target_path:
                    continue
                checked += 1
                if target_path.startswith("/"):
                    resolved = (ROOT / target_path.lstrip("/")).resolve()
                else:
                    resolved = (md_path.parent / target_path).resolve()
                if not resolved.exists():
                    rel = md_path.relative_to(ROOT).as_posix()
                    errors.append(f"Broken local link in {rel}:{line_no} -> {raw_target}")
    return checked


def is_placeholder_secret(match_text: str) -> bool:
    lower = match_text.lower()
    if any(marker in lower for marker in PLACEHOLDER_MARKERS):
        return True
    # Repeated identical characters after prefix (e.g., sk-aaaaaaaaaaaa...)
    if "-" in match_text:
        tail = match_text.split("-", 1)[1]
        if len(set(tail.lower())) <= 2:
            return True
    return False


def check_secrets(errors: list[str]) -> int:
    scanned = 0
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if set(path.parts) & IGNORED_PARTS:
            continue
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        try:
            data = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        scanned += 1
        rel = path.relative_to(ROOT).as_posix()
        for label, pattern in SECRET_PATTERNS:
            for match in pattern.finditer(data):
                matched = match.group(0)
                if not is_placeholder_secret(matched):
                    errors.append(f"Possible credential ({label}) in {rel}")
                    break
    return scanned


def main() -> int:
    errors: list[str] = []
    check_frontmatter(errors)
    discoverable_count = check_single_discoverable_skill(errors)
    mirrored_files = check_mirror_parity(errors)
    modules, template_count = check_structure_and_manifest(errors)
    check_playbook_hygiene(modules, errors)
    links_checked = check_markdown_links(errors)
    files_scanned = check_secrets(errors)

    if errors:
        print("VALIDATION FAILED")
        for err in errors:
            print(f"- {err}")
        return 1

    print("VALIDATION PASSED")
    print(f"Master skill: {MASTER}")
    print(f"Discoverable skill entries per tree: {discoverable_count}")
    print(f"Specialist modules: {len(modules)}")
    print(f"Templates: {template_count}")
    print(f"Mirrored files (normalized SHA-256 parity): {mirrored_files}")
    print(f"Local markdown links checked: {links_checked}")
    print(f"Text files scanned for secrets: {files_scanned}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
