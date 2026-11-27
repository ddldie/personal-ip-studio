"""Build a source-only ZIP from the audited release allowlist."""

import argparse
import hashlib
from pathlib import Path
import zipfile

from check_release import ROOT, release_files, validate


def package(destination, root=ROOT):
    root = root.resolve()
    destination = destination.resolve()
    if destination.is_relative_to(root):
        raise ValueError("keep release ZIPs outside the repository")
    problems = validate(root)
    if problems:
        raise ValueError("release check failed:\n" + "\n".join(problems))
    if destination.suffix.lower() != ".zip":
        raise ValueError("destination must end in .zip")
    files = release_files(root)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in files:
            name = "personal-ip-studio/" + path.relative_to(root).as_posix()
            info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes())
    return hashlib.sha256(destination.read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "personal-ip-studio-v0.1.0.zip")
    args = parser.parse_args()
    try:
        digest = package(args.output)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Packaging failed: {error}\n")
    print(f"ZIP: {args.output.resolve()}")
    print(f"SHA256: {digest}")
