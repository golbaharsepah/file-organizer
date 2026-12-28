"""Command-line interface for the preview-first file organizer."""

from __future__ import annotations

import argparse
from pathlib import Path

from organizer import organize_files


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Organize files into folders based on their file types."
    )
    parser.add_argument("folder", type=Path, help="Folder whose files should be organized")
    parser.add_argument(
        "--apply", action="store_true",
        help="Actually move files (without this flag, only show a preview).",
    )
    args = parser.parse_args()

    try:
        operations = organize_files(args.folder, dry_run=not args.apply)
    except (OSError, PermissionError) as error:
        print(f"Error: {error}")
        return 1

    if not operations:
        print("No files to organize.")
        return 0

    mode = "PREVIEW ONLY" if not args.apply else "FILES MOVED"
    print(f"{mode}: {len(operations)} file(s)")
    for operation in operations:
        print(f"  {operation.source.name} -> {operation.destination.parent.name}/{operation.destination.name}")

    if not args.apply:
        print("\nNothing has been moved. Run again with --apply to confirm.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
