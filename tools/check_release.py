"""Check allowlisted release files without collecting private working data."""

import json
from pathlib import Path, PurePosixPath
import re
import sys
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
TEXT_SUFFIXES = {".md", ".py", ".json", ".yaml", ".yml", ".html"}
SPECIAL_FILES = {"LICENSE", ".gitignore", ".gitattributes"}
PATTERNS = (
    ("absolute Windows path", re.compile(r"\b[A-Za-z]:[\\/]")),
    ("personal home path", re.compile(r"/(?:Users|home|root)/[^/\s\"'<>]+")),
    ("email address", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("mobile number", re.compile(r"(?<![\w])(?:\+?86[- ]?)?1[3-9]\d{9}(?![\w])")),
    ("private key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("access token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{25,})\b")),
    ("URL credentials", re.compile(r"https?://[^\s/:@]+:[^\s/@]+@")),
    ("assigned credential", re.compile(r"(?i)\b(?:api[_-]?key|access[_-]?token|client[_-]?secret)\b\s*[:=]\s*[\"'][A-Za-z0-9_./+\-=]{16,}[\"']")),
)


def audit_text(text):
    """Report categories and line numbers, never reproduce a possible secret."""
    issues = []
    for line_number, line in enumerate(text.splitlines(), 1):
        for label, pattern in PATTERNS:
            if pattern.search(line):
                issues.append(f"line {line_number}: possible {label}")
    return issues


def release_files(root=ROOT):
    root = root.resolve()
    entries = json.loads((root / "release-files.json").read_text(encoding="utf-8"))
    if not isinstance(entries, list) or not entries or any(not isinstance(e, str) for e in entries):
        raise ValueError("release-files.json must be a non-empty list of file paths")
    if len(entries) != len(set(entries)):
        raise ValueError("duplicate release file")
    files = []
    for entry in entries:
        relative = PurePosixPath(entry)
        if not entry or relative.is_absolute() or ".." in relative.parts or "\\" in entry or ":" in entry:
            raise ValueError("release file must be a relative POSIX path")
        if ".git" in relative.parts or "__pycache__" in relative.parts:
            raise ValueError("Git internals and caches cannot be released")
        path = root.joinpath(*relative.parts)
        if not path.resolve().is_relative_to(root):
            raise ValueError("release path escapes the project")
        for component in (path, *path.parents):
            if component == root:
                break
            if component.is_symlink() or getattr(component, "is_junction", lambda: False)():
                raise ValueError("linked release paths are not allowed")
        if not path.is_file():
            raise ValueError(f"missing release file: {entry}")
        if path.suffix not in TEXT_SUFFIXES and path.name not in SPECIAL_FILES:
            raise ValueError(f"unsupported release file type: {entry}")
        if path.stat().st_size > 2_000_000:
            raise ValueError(f"unexpectedly large release file: {entry}")
        files.append(path)
    return files


def validate(root=ROOT):
    root = root.resolve()
    try:
        files = release_files(root)
    except (OSError, ValueError, TypeError) as error:
        return [str(error)]
    issues = []
    required = {
        "README.md", "LICENSE", ".gitignore", ".gitattributes", "release-files.json",
        "skills/personal-ip-studio/SKILL.md", "skills/personal-ip-studio/agents/openai.yaml",
        "skills/personal-ip-studio/scripts/build_gallery.py", "skills/personal-ip-studio/assets/gallery.html",
    }
    included = {p.relative_to(root).as_posix() for p in files}
    for missing in sorted(required - included):
        issues.append(f"required file not included: {missing}")
    for path in files:
        relative = path.relative_to(root).as_posix()
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            issues.append(f"{relative}: cannot read as UTF-8")
            continue
        issues.extend(f"{relative}: {message}" for message in audit_text(content))
        if path.suffix == ".md":
            for target in re.findall(r"\[[^\]\n]+\]\(([^)\s]+)\)", content):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target = unquote(target.split("#", 1)[0])
                destination = (path.parent / target).resolve()
                if not destination.is_relative_to(root) or not destination.exists():
                    issues.append(f"{relative}: broken or escaping relative link")
                elif destination.is_file() and destination.relative_to(root).as_posix() not in included:
                    issues.append(f"{relative}: linked file is not included in release")
    skill = root / "skills/personal-ip-studio/SKILL.md"
    if skill.is_file():
        text = skill.read_text(encoding="utf-8")
        front = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
        if not front or not re.search(r"^name: personal-ip-studio$", front.group(1), re.M):
            issues.append("SKILL.md: missing or invalid name frontmatter")
        if not front or not re.search(r"^description: \S.+$", front.group(1), re.M):
            issues.append("SKILL.md: missing description frontmatter")
    return issues


if __name__ == "__main__":
    problems = validate()
    if problems:
        for problem in problems:
            print(problem, file=sys.stderr)
        sys.exit(1)
    print(f"Release check passed: {len(release_files())} allowlisted UTF-8 files; relative links valid.")
