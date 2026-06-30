# Metadata Add-on: ExifTool Inspect & Purge

`metadata_addon.py` is a local ExifTool wrapper for inspecting and cleaning media metadata after vision-based renaming. It contains no private paths or credentials and does not send files to any external service.

## Install Or Check ExifTool

Linux:

```bash
python3 metadata_addon.py install-exiftool
```

Manual Linux install equivalent:

```bash
sudo apt update
sudo apt install -y libimage-exiftool-perl
exiftool -ver
```

macOS uses Homebrew when available:

```bash
python3 metadata_addon.py install-exiftool
```

Windows uses `winget` when available:

```powershell
py -3 metadata_addon.py install-exiftool
```

Check the installed version:

```bash
python3 metadata_addon.py check
```

## Focused Metadata Review

Show privacy-relevant and media-relevant tags for a folder recursively:

```bash
python3 metadata_addon.py focused-dump ./images
```

Only inspect one folder level:

```bash
python3 metadata_addon.py focused-dump ./images --no-recursive
```

## Safe Metadata Purge

Preview the ExifTool purge command without changing files:

```bash
python3 metadata_addon.py purge --dry-run ./images
```

Rewrite files and purge writable metadata:

```bash
python3 metadata_addon.py purge --yes ./images
```

The purge keeps visual/date-critical metadata:

- Orientation
- ICC color profile
- EXIF original/create date
- QuickTime create date

The purge removes common privacy metadata:

- GPS tags
- MakerNotes
- XMP
- IPTC
- comments/descriptions/authors where ExifTool can write them
- QuickTime modify/track/media modify dates

## Important Notes

- Image/video pixels are not re-encoded by this wrapper, so visual quality should not change.
- File hashes/signatures change whenever metadata is rewritten.
- Signed PDFs or signed documents may have invalidated signatures after metadata changes.
- Filesystem facts such as filename, file size, MIME type, access time, and inode change time are not embedded metadata and cannot be removed from the file by ExifTool.
- `purge` refuses to rewrite files unless `--yes` is supplied. Use `--dry-run` first.
