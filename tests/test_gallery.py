import copy
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from urllib.parse import quote
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from demo_gallery import load_gallery, make_demo, png_bytes


class GalleryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name) / "demo"
        self.output = make_demo(self.directory)
        self.gallery = load_gallery()
        self.manifest = json.loads((self.directory / "manifest.json").read_text(encoding="utf-8"))

    def test_complete_gallery_links_to_every_original_and_palette(self):
        html = self.output.read_text(encoding="utf-8")
        self.assertEqual(html.count("<article id="), 14)
        for filename in self.gallery.FILES:
            self.assertIn(f'href="{quote(filename)}"', html)
            self.assertTrue((self.directory / filename).is_file())
        self.assertIn("#5B8F8A · RGB 91, 143, 138", html)
        self.assertNotIn("<!--PAGES-->", html)
        self.assertNotIn("<!--OPTIONS-->", html)

    def test_notes_and_prompts_cannot_inject_html(self):
        record = self.manifest["images"][self.gallery.FILES[0]]
        record["design"] = '<script>alert("demo")</script>'
        record["prompts"] = ['<img src="x" onerror="alert(1)">']
        result = self.gallery.build(self.directory, self.manifest).read_text(encoding="utf-8")
        self.assertNotIn('<script>alert("demo")</script>', result)
        self.assertNotIn('<img src="x"', result)
        self.assertIn("&lt;script&gt;", result)

    def test_incomplete_or_extra_image_records_are_rejected(self):
        for change in ("missing", "extra"):
            with self.subTest(change=change):
                manifest = copy.deepcopy(self.manifest)
                if change == "missing":
                    del manifest["images"][self.gallery.FILES[0]]
                else:
                    manifest["images"]["extra.png"] = {}
                with self.assertRaises(ValueError):
                    self.gallery.build(self.directory, manifest)

    def test_missing_original_and_malformed_png_are_rejected(self):
        original = self.directory / self.gallery.FILES[0]
        original.unlink()
        with self.assertRaises(OSError):
            self.gallery.build(self.directory, self.manifest)
        original.write_bytes(b"not a PNG")
        with self.assertRaises(ValueError):
            self.gallery.build(self.directory, self.manifest)

    def test_invalid_palette_cannot_enter_css(self):
        self.manifest["colors"][0]["hex"] = "red;display:none"
        with self.assertRaises(ValueError):
            self.gallery.build(self.directory, self.manifest)

    def test_demo_refuses_to_replace_existing_deliveries(self):
        with self.assertRaises(ValueError):
            make_demo(self.directory)
        self.assertTrue(self.output.is_file())

    def test_demo_png_is_valid_compressed_rgb_with_crc(self):
        data = png_bytes(8, 5, (50, 70, 90))
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        offset = 8
        kinds = []
        while offset < len(data):
            size = struct.unpack(">I", data[offset:offset + 4])[0]
            kind = data[offset + 4:offset + 8]
            payload = data[offset + 8:offset + 8 + size]
            crc = struct.unpack(">I", data[offset + 8 + size:offset + 12 + size])[0]
            self.assertEqual(crc, zlib.crc32(kind + payload) & 0xFFFFFFFF)
            kinds.append(kind)
            if kind == b"IDAT":
                self.assertEqual(len(zlib.decompress(payload)), (1 + 8 * 3) * 5)
            offset += size + 12
        self.assertEqual(kinds, [b"IHDR", b"IDAT", b"IEND"])


if __name__ == "__main__":
    unittest.main()
