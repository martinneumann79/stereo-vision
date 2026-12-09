"""The image folders, and numbering and saving the images (img_<number>.png)."""

from pathlib import Path

import cv2 as cv
from cv2.typing import MatLike

DATA_DIR = Path("data")  # relative: run from the project root
SINGLE_DIR = DATA_DIR / "single"
STEREO_DIR = DATA_DIR / "stereo"
SCENE_DIR = STEREO_DIR / "scene"


def list_images(folder: Path) -> list[Path]:
    """Return the img_<number>.png files in `folder` (not in subfolders), sorted."""
    paths = folder.glob("img_*.png")
    return sorted(p for p in paths if p.stem.removeprefix("img_").isdecimal())


def list_pairs(folder: Path) -> list[tuple[Path, Path]]:
    """Return the (left, right) images with the same name in folder/left/ and right/."""
    dir_r = folder / "right"
    pairs = []
    for path_l in list_images(folder / "left"):
        path_r = dir_r / path_l.name
        if path_r.exists():
            pairs.append((path_l, path_r))
        else:
            print(f"{path_l.name}: not in {dir_r}/, skipped")
    return pairs


def next_image_index(folder: Path) -> int:
    """Return the next free image number in `folder`."""
    numbers = [int(p.stem.removeprefix("img_")) for p in list_images(folder)]
    return max(numbers, default=-1) + 1


def save_frame(frame: MatLike, folder: Path, index: int) -> Path:
    """Save `frame` as folder/img_<index>.png (lossless) and return the path."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"img_{index:03d}.png"
    if not cv.imwrite(str(path), frame):
        raise OSError(f"Could not write {path}.")
    return path
