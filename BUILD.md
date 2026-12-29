# Build and verification

The public package contains eight TrueType fonts. It has no scripts or executable code. It overlays Kobo's default sans and serif families to make modern Hangul available during startup. It does not change the installed firmware version or translate the interface.

## Target

Kobo Aura ONE, N709, device identifier ending in 373, software 4.38.23852. [Kobo's update service](https://api.kobobooks.com/1.0/UpgradeCheck/Device/00000000-0000-0000-0000-000000000373/kobo/4.0.0/N000000000000) identified the [October 2026 stock package](https://ereaderfiles.kobo.com/firmwares/kobo6/Oct2026/kobo-update-4.38.23852.zip). The build verifies its SHA-256 and inspects its archive directory for all eight expected paths. Only independently built, openly licensed replacements go into the release.

This is an unofficial modification. Kobo has no affiliation with this project. The archive expands to approximately 21.6 MiB on the system partition. Free space shown on the USB drive refers to a different partition. Skip installation on heavily modified readers if system space is uncertain. Keep your existing backup.

## Reproduce

Use Python 3.12 and curl. Run these commands in a fresh checkout on macOS or Linux.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-test.txt
.venv/bin/python build.py
.venv/bin/python -m unittest -v
```

The first build downloads the sources pinned in [sources.json](sources.json) to `.cache`. It writes `dist/KoboRoot.tgz` and `dist/SHA256SUMS.txt`. The alternative ZIP contains the identical TGZ. Different compression libraries may produce different compressed hashes.

The tests run FreeType and HarfBuzz against each face, compare all 11,172 modern Hangul syllables to their decomposed spellings, check the technical family names and embedded licenses, and reject unexpected inputs and archive paths. A prior build using the same font slots was reported working on this Aura ONE firmware immediately after a restart. Check book titles and collection names again after installing this release.

## Font changes and licenses

* [Nanum Gothic](licenses/NanumGothic.txt) and [Nanum Myeongjo](licenses/NanumMyeongjo.txt) supply Korean glyphs. The build adds modern standalone jamo mappings and retains full modern Hangul coverage in all four styles of each family.
* [Noto Sans and Noto Serif](licenses/Noto.txt) supply additional Latin, Greek and Cyrillic characters and Latin emphasis. Hangul stays upright. Some accented letters may be clipped in very tight rows. Embedded fonts, Hanja and other scripts may behave differently.
* The fonts use the SIL Open Font License 1.1. Each face includes the original copyright notices and license texts in its name table. The [MIT license](LICENSE) applies to the build and test code.
* The firmware looks up the technical aliases `Avenir Next` and `Georgia`. They are retained solely for Kobo compatibility. No original commercial font files are distributed. Names and trademarks belong to their respective owners.

The [community font mapping guide](https://github.com/lelinhtinh/kobo-tieng-viet/wiki/C%C3%A1ch-t%E1%BA%A1o-font-Ti%E1%BA%BFng-Vi%E1%BB%87t-cho-Kobo) documents the replacement technique. For stock restoration, use [Kobo's official instructions](https://help.kobo.com/hc/en-us/articles/35059171032727-Manually-Updating-your-Kobo-eReader-device-Firmware) with the exact matching archive.
