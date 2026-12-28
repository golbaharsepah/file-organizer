"""Safe, preview-first file organization utilities."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path


CATEGORY_EXTENSIONS: dict[str, set[str]] = {
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff", ".webp", ".svg"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "Videos": {".mp4", ".mov", ".avi", ".mkv", ".webm", ".wmv"},
    "Archives": {".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".java", ".cpp", ".c", ".h", ".json", ".xml", ".yml", ".yaml", ".md"},
}


@dataclass(frozen=True)
class MoveOperation:
    source: Path
    destination: Path


def category_for_file(file_path: Path) -> str:
    """Return a category based on a file's suffix; unknown types go to Other."""
    suffix = file_path.suffix.lower()
    for category, extensions in CATEGORY_EXTENSIONS.items():
        if suffix in extensions:
            return category
    return "Other"


def _available_destination(destination: Path) -> Path:
    """Choose a destination that does not currently exist, preserving the suffix."""
    if not destination.exists():
        return destination

    counter = 1
    while True:
        candidate = destination.with_name(
            f"{destination.stem} ({counter}){destination.suffix}"
        )
        if not candidate.exists():
            return candidate
        counter += 1


def build_move_plan(folder: str | Path) -> list[MoveOperation]:
    """Build a sorted plan for regular files directly inside *folder*."""
    root = Path(folder).expanduser()
    if not root.exists():
        raise FileNotFoundError(f"Folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Path is not a directory: {root}")

    operations: list[MoveOperation] = []
    for source in sorted(root.iterdir(), key=lambda item: item.name.lower()):
        if not source.is_file():
            continue
        category_folder = root / category_for_file(source)
        destination = _available_destination(category_folder / source.name)
        operations.append(MoveOperation(source=source, destination=destination))
    return operations


def organize_files(folder: str | Path, *, dry_run: bool = True) -> list[MoveOperation]:
    """Preview or perform organization. Returns the planned operations.

    The default is a dry run: no directories are created and no files are moved.
    """
    operations = build_move_plan(folder)
    if dry_run:
        return operations

    for operation in operations:
        operation.destination.parent.mkdir(parents=True, exist_ok=True)
        # Re-check immediately before moving to reduce accidental overwrites if
        # the destination changed after the plan was built.
        destination = _available_destination(operation.destination)
        shutil.move(str(operation.source), str(destination))
    return operations
