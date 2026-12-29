"""Verify the exact public archive without relying on a connected reader."""
import io
import tarfile
import tempfile
import unicodedata
import unittest
from pathlib import Path

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import ImageFont

import build

DIST = build.HERE / "dist"
SAMPLE = "책 제목 · 작가 이름 01 가나다 한글 책장 값 꿩 읽고 싶은 책 뷁 힣"
LATIN = "Bibliothèque Bücher Español Português Italiano Nederlands Éditions Český Ελληνικά Книги"
SYLLABLES = "".join(map(chr, range(0xAC00, 0xD7A4)))


def shaped(font, text):
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [g.codepoint for g in buf.glyph_infos]


class FirmwareTest(unittest.TestCase):
    def test_archive(self):
        file = DIST / "KoboRoot.tgz"
        self.assertEqual((DIST / "SHA256SUMS.txt").read_text(),
                         f"{build.sha(file.read_bytes())}  KoboRoot.tgz\n")
        with tarfile.open(file, mode="r:gz") as archive:
            members = archive.getmembers()
            self.assertEqual(len(members), 8)
            self.assertEqual({m.name for m in members}, build.FILES)
            for m in members:
                self.assertTrue(m.isfile() and m.mode == 0o644 and m.uid == m.gid == 0)
                self.assertTrue(m.name.endswith(".ttf") and ".." not in m.name)
            for family, (base, _, files) in build.FACES.items():
                for style, name in zip(build.STYLES, files):
                    with self.subTest(file=name):
                        data = archive.extractfile(build.PREFIX + name).read()
                        self.assertEqual(data[:4], b"\x00\x01\x00\x00")
                        t = TTFont(io.BytesIO(data), checkChecksums=2)
                        for tag in t.reader.keys():
                            t.reader[tag]
                        names = t["name"]
                        self.assertEqual(names.getBestFamilyName(), family)
                        self.assertEqual(names.getBestSubFamilyName(), style)
                        self.assertIn("NHN", names.getDebugName(0))
                        self.assertIn("Google", names.getDebugName(0))
                        for key in (base, "Noto"):
                            license_file = build.HERE / "licenses" / (key + ".txt")
                            self.assertIn(license_file.read_text(), names.getDebugName(13))
                        for record in names.names:
                            if record.nameID in (1, 2, 3, 4, 6, 16, 17):
                                self.assertNotRegex(record.toUnicode(), "Nanum|Naver|나눔")
                        self.assertTrue(t["OS/2"].ulCodePageRange1 & (1 << 19))
                        cmap = t.getBestCmap()
                        for code in build.KOREAN:
                            self.assertNotEqual(t["glyf"][cmap[code]].numberOfContours, 0)
                        font = hb.Font(hb.Face(data))
                        complete = shaped(font, SYLLABLES)
                        self.assertEqual(len(complete), 11172)
                        self.assertEqual(len(set(complete)), 11172)
                        self.assertNotIn(0, complete)
                        self.assertEqual(complete, shaped(font, unicodedata.normalize("NFD", SYLLABLES)))
                        for text in (SAMPLE, LATIN, "ㄱㄲㄴㄷㄹㅏㅐㅣ", "My Books 123"):
                            self.assertNotIn(0, shaped(font, text))
                            image_font = ImageFont.truetype(io.BytesIO(data), 44)
                            self.assertIsNotNone(image_font.getmask(text).getbbox())

    def test_bad_download_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)
            (path / build.FIRMWARE).write_bytes(b"wrong model or incomplete data")
            with self.assertRaises(ValueError):
                build.download(path, build.FIRMWARE)

    def test_unknown_or_missing_files_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                build.write_archive(Path(td), {"unexpected": b"extra"})
            self.assertFalse((Path(td) / "KoboRoot.tgz").exists())


if __name__ == "__main__":
    unittest.main()
