# Kobo Korean font patch

[한국어 안내](README.md) · [Release and checksums](https://github.com/2J/kobo-korean/releases/tag/v1.0.0)

Show Korean book titles, author names and collections immediately after a restart, even before opening a book.

**[Kobo Aura ONE (N709)](https://help.kobo.com/hc/en-us/articles/360019127213-Kobo-Aura-ONE) with software 4.38.23852 only.** Check **More → Settings → Device information → Software version**. [Find your version](https://help.kobo.com/hc/en-us/articles/360024773213-Find-your-eReader-s-software-version). The patch cannot detect your model. Skip it on any other model or version.

## [Download KoboRoot.tgz ↓](https://github.com/2J/kobo-korean/releases/download/v1.0.0/KoboRoot.tgz)

1. Charge the reader and back up important books and notes. Connect it by USB and tap **Connect**.
2. Copy **the unopened file** to **`.kobo`** inside the **KOBOeReader** drive. If a file with the same name is already there, let that update finish first.
3. **Safely eject** the drive. Let Kobo finish updating and restarting without interrupting power.

```text
KOBOeReader
└── .kobo
    └── KoboRoot.tgz
```

To reveal hidden folders, press **⌘ Shift .** in Finder or use **View → Show → Hidden items** in Windows Explorer.<br>
If Safari unpacked the download, [get the ZIP](https://github.com/2J/kobo-korean/releases/download/v1.0.0/Kobo-Korean-Aura-ONE.zip). Unzip only the outer ZIP and copy the intact `KoboRoot.tgz`.

## Check the result

Before opening a book, look at **My Books → Books** and **Collections**. For missing Hangul inside a book, try **Aa → Font Face → Georgia**. Some books enforce their own fonts.

This unofficial patch replaces eight system fonts. English typography also changes. Menu translation and Korean keyboard input are outside its scope. Hanja and other languages may have different glyph coverage.

## Restore the original fonts

For the same model and version, [download Kobo’s official ZIP](https://ereaderfiles.kobo.com/firmwares/kobo6/Oct2026/kobo-update-4.38.23852.zip) and follow [Kobo’s manual update instructions](https://help.kobo.com/hc/en-us/articles/35059171032727-Manually-Updating-your-Kobo-eReader-device-Firmware). A stock reinstall uses **all the contents of the outer ZIP** and may overwrite other modifications. Never downgrade a newer device.

Firmware updates can replace the patch. Check compatibility again after an update.

[Build, test and license details](BUILD.md)
