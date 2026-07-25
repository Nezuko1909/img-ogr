"""Image organizer CLI/GUI application.

The application scans a chosen root folder for image files, classifies them by
orientation (Landscape, Portrait, Square), and moves them into destination
folders created directly inside the selected root folder.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox
from typing import Dict, List, Tuple

from PIL import Image, UnidentifiedImageError

SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def discover_images(root: Path) -> Tuple[List[Path], int]:
    """Return supported image paths and count skipped non-image files."""
    discovered: List[Path] = []
    skipped_count = 0
    if not root.exists():
        raise FileNotFoundError(f"Folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Not a directory: {root}")

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.lower() in SUPPORTED_EXTENSIONS:
            discovered.append(path)
        else:
            skipped_count += 1
    return discovered, skipped_count


def classify_image(path: Path) -> str:
    """Classify an image by its width and height.

    The returned category is one of Landscape, Portrait, or Square.
    """
    try:
        with Image.open(path) as image:
            width, height = image.size
    except (UnidentifiedImageError, OSError, PermissionError) as exc:
        raise RuntimeError(f"Could not read image {path}: {exc}") from exc

    if width > height:
        return "Landscape"
    if height > width:
        return "Portrait"
    return "Square"


def _build_destination_path(root: Path, category: str, filename: str) -> Path:
    """Create a unique destination path for the given filename."""
    destination_dir = root / category
    destination_dir.mkdir(exist_ok=True)

    destination_path = destination_dir / filename
    if destination_path.exists():
        stem = destination_path.stem
        suffix = destination_path.suffix
        counter = 1
        while True:
            candidate = destination_dir / f"{stem}_{counter}{suffix}"
            if not candidate.exists():
                return candidate
            counter += 1
    return destination_path


def organize_images(root: Path) -> Dict[str, int]:
    """Move supported images into orientation-based folders beneath the root."""
    root = root.resolve()
    summary = {"processed": 0, "moved": 0, "skipped": 0}
    if not root.exists():
        raise FileNotFoundError(f"Folder does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Not a directory: {root}")

    image_paths, skipped_non_images = discover_images(root)
    summary["skipped"] += skipped_non_images
    for image_path in image_paths:
        summary["processed"] += 1
        try:
            category = classify_image(image_path)
            destination_path = _build_destination_path(root, category, image_path.name)
            shutil.move(str(image_path), str(destination_path))
            summary["moved"] += 1
        except (RuntimeError, PermissionError, OSError) as exc:
            summary["skipped"] += 1
            print(f"Skipped {image_path}: {exc}", file=sys.stderr)

    return summary


def run_cli(folder_path: str | None = None) -> Dict[str, int]:
    """Run the organizer through the command line interface."""
    target = Path(folder_path).expanduser() if folder_path else Path.cwd()
    summary = organize_images(target)
    print(f"Processed: {summary['processed']}")
    print(f"Moved: {summary['moved']}")
    print(f"Skipped: {summary['skipped']}")
    return summary


def run_gui() -> None:
    """Launch a minimal Tkinter-based graphical interface."""
    root = tk.Tk()
    root.title("Image Organizer")
    root.geometry("420x180")

    def choose_directory() -> None:
        folder = filedialog.askdirectory(title="Select root folder")
        if not folder:
            return
        try:
            summary = organize_images(Path(folder))
        except (FileNotFoundError, NotADirectoryError) as exc:
            messagebox.showerror("Error", str(exc))
            return

        messagebox.showinfo(
            "Done",
            f"Processed: {summary['processed']}\nMoved: {summary['moved']}\nSkipped: {summary['skipped']}",
        )

    label = tk.Label(root, text="Choose a root folder to organize images into Orientation folders.")
    label.pack(pady=(16, 8))

    button = tk.Button(root, text="Select Folder", command=choose_directory)
    button.pack(pady=8)

    root.mainloop()


def main() -> None:
    """CLI entry point."""
    parser = argparse.ArgumentParser(description="Organize images by orientation")
    parser.add_argument("folder", nargs="?", help="Root folder containing images")
    parser.add_argument("--gui", action="store_true", help="Launch the graphical interface")
    args = parser.parse_args()

    if args.gui:
        run_gui()
    else:
        run_cli(args.folder)


if __name__ == "__main__":
    main()
