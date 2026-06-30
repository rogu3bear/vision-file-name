#!/usr/bin/env python3
"""ExifTool metadata add-on for Vision File Name.

This module intentionally contains no private paths or credentials.  It wraps
ExifTool for local media folders so users can inspect or purge metadata after
vision-based renaming.
"""

import argparse
import platform
import shutil
import subprocess
import sys
from pathlib import Path


MEDIA_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
    ".gif",
    ".tif",
    ".tiff",
    ".heic",
    ".heif",
    ".mp4",
    ".mov",
    ".mkv",
    ".avi",
    ".webm",
    ".m4v",
    ".pdf",
}

PRESERVE_PURGE_ARGS = [
    "-overwrite_original",
    "-all=",
    "-tagsfromfile",
    "@",
    "-EXIF:Orientation",
    "-ICC_Profile",
    "-EXIF:DateTimeOriginal",
    "-EXIF:CreateDate",
    "-QuickTime:CreateDate",
    "-XMP:All=",
    "-IPTC:All=",
    "-MakerNotes:All=",
    "-GPS:All=",
    "-QuickTime:ModifyDate=",
    "-QuickTime:TrackCreateDate=",
    "-QuickTime:TrackModifyDate=",
    "-QuickTime:MediaCreateDate=",
    "-QuickTime:MediaModifyDate=",
]

FOCUSED_TAG_ARGS = [
    "-FileName",
    "-FileType",
    "-MIMEType",
    "-ImageSize",
    "-Duration",
    "-Orientation",
    "-ICC_Profile:ProfileDescription",
    "-DateTimeOriginal",
    "-CreateDate",
    "-ModifyDate",
    "-Make",
    "-Model",
    "-Software",
    "-Artist",
    "-Creator",
    "-Author",
    "-Copyright",
    "-Title",
    "-Description",
    "-ImageDescription",
    "-Caption-Abstract",
    "-Subject",
    "-Keywords",
    "-Comment",
    "-UserComment",
    "-GPS:All",
    "-MakerNotes:All",
    "-XMP:All",
    "-IPTC:All",
]


def exiftool_path():
    return shutil.which("exiftool")


def run_command(args, *, dry_run=False):
    print("$ " + " ".join(quote_arg(arg) for arg in args))
    if dry_run:
        return subprocess.CompletedProcess(args, 0)
    return subprocess.run(args, check=False)


def quote_arg(value):
    text = str(value)
    if not text:
        return "''"
    if any(ch.isspace() or ch in "\"'\\$`" for ch in text):
        return "'" + text.replace("'", "'\"'\"'") + "'"
    return text


def iter_media_files(paths, recursive=True):
    for raw in paths:
        path = Path(raw).expanduser()
        if path.is_file():
            if path.suffix.lower() in MEDIA_EXTENSIONS:
                yield path
            continue

        if not path.is_dir():
            print(f"Skipping missing path: {path}", file=sys.stderr)
            continue

        iterator = path.rglob("*") if recursive else path.iterdir()
        for child in iterator:
            if child.is_file() and child.suffix.lower() in MEDIA_EXTENSIONS:
                yield child


def require_exiftool():
    exe = exiftool_path()
    if not exe:
        print("ExifTool is not installed or not on PATH.", file=sys.stderr)
        print("Run: python metadata_addon.py install-exiftool", file=sys.stderr)
        raise SystemExit(2)
    return exe


def install_exiftool(args):
    system = platform.system().lower()

    if system == "linux":
        commands = [
            ["sudo", "apt", "update"],
            ["sudo", "apt", "install", "-y", "libimage-exiftool-perl"],
        ]
    elif system == "darwin":
        commands = [["brew", "install", "exiftool"]]
    elif system == "windows":
        commands = [["winget", "install", "-e", "--id", "OliverBetz.ExifTool"]]
    else:
        print(f"Unsupported OS for automatic install: {platform.system()}", file=sys.stderr)
        return 1

    for command in commands:
        result = run_command(command, dry_run=args.dry_run)
        if result.returncode != 0:
            return result.returncode

    return check_exiftool(args)


def check_exiftool(_args):
    exe = exiftool_path()
    if not exe:
        print("ExifTool: missing")
        return 1

    print(f"ExifTool: {exe}")
    version = subprocess.run([exe, "-ver"], text=True, capture_output=True, check=False)
    print(f"Version: {version.stdout.strip() or 'unknown'}")
    return version.returncode


def focused_dump(args):
    exe = require_exiftool()
    files = list(iter_media_files(args.paths, recursive=not args.no_recursive))
    if not files:
        print("No supported media files found.")
        return 0

    command = [exe, "-a", "-G1", "-s", *FOCUSED_TAG_ARGS, *map(str, files)]
    return run_command(command, dry_run=False).returncode


def purge_metadata(args):
    exe = require_exiftool()
    files = list(iter_media_files(args.paths, recursive=not args.no_recursive))
    if not files:
        print("No supported media files found.")
        return 0

    print(f"Files selected: {len(files)}")
    print("Preserving: orientation, ICC color profile, original/create dates.")
    print("Removing: writable EXIF/XMP/IPTC/MakerNotes/GPS and modify-date metadata.")
    print("Note: file hashes/signatures change when metadata is rewritten.")

    if not args.yes and not args.dry_run:
        print("Refusing to purge without --yes. Use --dry-run to preview the command.")
        return 2

    command = [exe, *PRESERVE_PURGE_ARGS, *map(str, files)]
    return run_command(command, dry_run=args.dry_run).returncode


def build_parser():
    parser = argparse.ArgumentParser(
        description="ExifTool metadata add-on for Vision File Name.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    install = subparsers.add_parser("install-exiftool", help="Install ExifTool with the local OS package manager.")
    install.add_argument("--dry-run", action="store_true", help="Print install commands without running them.")
    install.set_defaults(func=install_exiftool)

    check = subparsers.add_parser("check", help="Check ExifTool availability and version.")
    check.set_defaults(func=check_exiftool)

    dump = subparsers.add_parser("focused-dump", help="Show focused metadata for files or folders.")
    dump.add_argument("paths", nargs="+", help="Files or folders to inspect.")
    dump.add_argument("--no-recursive", action="store_true", help="Do not recurse into subfolders.")
    dump.set_defaults(func=focused_dump)

    purge = subparsers.add_parser("purge", help="Purge writable metadata while preserving safe visual/date tags.")
    purge.add_argument("paths", nargs="+", help="Files or folders to purge.")
    purge.add_argument("--no-recursive", action="store_true", help="Do not recurse into subfolders.")
    purge.add_argument("--dry-run", action="store_true", help="Print the ExifTool command without changing files.")
    purge.add_argument("--yes", action="store_true", help="Actually rewrite files.")
    purge.set_defaults(func=purge_metadata)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
