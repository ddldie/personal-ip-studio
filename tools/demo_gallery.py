"""Build a gallery using synthetic color-block PNGs, with no AI service calls."""

import argparse
import importlib.util
import json
from pathlib import Path
import struct
import zlib


ROOT = Path(__file__).resolve().parents[1]


def load_gallery():
    path = ROOT / "skills/personal-ip-studio/scripts/build_gallery.py"
    spec = importlib.util.spec_from_file_location("ip_gallery", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def png_bytes(width, height, color):
    """Return a valid RGB PNG of synthetic blocks; no identity-bearing metadata."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    left = bytes(color)
    right = bytes(min(255, value + 40) for value in color)
    row = left * (width // 2) + right * (width - width // 2)
    raw = (b"\x00" + row) * height
    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


def make_demo(directory):
    directory = directory.resolve()
    if directory.exists() and (not directory.is_dir() or any(directory.iterdir())):
        raise ValueError("demo destination must be an empty directory; existing files are never replaced")
    directory.mkdir(parents=True, exist_ok=True)
    gallery = load_gallery()
    manifest = json.loads((ROOT / "examples/gallery-manifest.example.json").read_text(encoding="utf-8"))
    for index, filename in enumerate(gallery.FILES):
        width, height = (300, 400) if filename.startswith("08-") else (640, 360)
        color = (60 + index * 7, 100 + index * 5, 130 + index * 3)
        (directory / filename).write_bytes(png_bytes(width, height, color))
    (directory / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return gallery.build(directory, manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "outputs/demo")
    args = parser.parse_args()
    try:
        result = make_demo(args.output)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, f"Demo failed: {error}\n")
    print("Synthetic demo only: these are placeholder blocks, not AI-generated design assets.")
    print(result)
