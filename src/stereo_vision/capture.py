"""Capture images from the left, right or both cameras.

Based on the tutorial "Getting Started with Videos":
https://docs.opencv.org/5.0/py_tutorials/py_gui/py_video_display/py_video_display.html
"""

import cv2 as cv
import numpy as np
from cv2.typing import MatLike

from stereo_vision.cameras import (
    camera_label,
    open_camera,
    read_frames,
    time_offset,
    video_mode,
)
from stereo_vision.chessboard import PATTERN, find_corners
from stereo_vision.images import (
    SCENE_DIR,
    SINGLE_DIR,
    STEREO_DIR,
    next_image_index,
    save_frame,
)

# With two cameras, queue only the newest frame. With OpenCV's default of 4, the
# left frame was 163 ms older than the right one.
BUFFERSIZE = 1

KEY_SAVE = ord(" ")
KEYS_QUIT = (ord("q"), 27)  # 27 = ESC
GREEN = (0, 255, 0)  # BGR
RED = (0, 0, 255)
BOARD = f"{PATTERN[0]}x{PATTERN[1]} chessboard"


def capture(camera: str) -> None:
    """Preview `camera` (left, right, stereo or scene). SPACE saves, q or ESC quits.

    SPACE saves only if the chessboard is found in every image, except for scene.
    """
    scene = camera == "scene"
    if camera in ("left", "right"):
        sides, out_dir = (camera,), SINGLE_DIR
    else:
        sides, out_dir = ("left", "right"), SCENE_DIR if scene else STEREO_DIR
    dirs = [out_dir / side for side in sides]
    caps: list[cv.VideoCapture] = []
    saved = 0
    try:
        for side in sides:
            cap = open_camera(side)
            caps.append(cap)
            if len(sides) == 2 and not cap.set(cv.CAP_PROP_BUFFERSIZE, BUFFERSIZE):
                print(
                    f"warning: the {side} camera keeps its default frame queue, "
                    "so its frames can lag"
                )
        labels = [camera_label(side) for side in sides]
        frames = read_frames(caps)
        sizes = [f"{frame.shape[1]}x{frame.shape[0]}" for frame in frames]
        if len(set(sizes)) > 1:
            raise RuntimeError(
                f"The left camera delivers {sizes[0]}, the right one {sizes[1]}."
            )
        size = sizes[0]
        # Continue the numbering, the same in both folders.
        index = max(next_image_index(d) for d in dirs)
        window = " + ".join(labels)
        for label, cap in zip(labels, caps):
            print(f"{label}: {size} px, {video_mode(cap)}")
        print("Saving to " + " and ".join(f"{d}/" for d in dirs))
        if scene:
            print("SPACE = save the pair, with or without the board, q / ESC = quit")
        else:
            where = "" if len(sides) == 1 else " in both images"
            print(f"SPACE = save (only if the {BOARD} is found{where}), q / ESC = quit")
        hint = "scene: SPACE saves every pair" if scene else "SPACE save"
        while True:
            results = [find_corners(frame) for frame in frames]
            previews = []
            for label, frame, (found, corners) in zip(labels, frames, results):
                preview = frame.copy()  # the saved frame stays clean
                if found:
                    cv.drawChessboardCorners(preview, PATTERN, corners, found)
                status, color = ("found", GREEN) if found else ("not found", RED)
                draw_text(preview, f"{label}: {status}", 1, color)
                previews.append(preview)
            preview = np.hstack(previews)
            draw_text(preview, f"saved: {saved} | {size} | {hint}, q quit")
            if len(caps) == 2:
                draw_text(preview, f"offset {time_offset(*caps):+.0f} ms", 2)
            cv.imshow(window, preview)
            key = cv.waitKey(1) & 0xFF
            if key == KEY_SAVE:
                missing = [s for s, (found, _) in zip(sides, results) if not found]
                if scene or not missing:
                    paths = [save_frame(f, d, index) for f, d in zip(frames, dirs)]
                    saved += 1
                    index += 1
                    print("saved " + " and ".join(str(p) for p in paths))
                else:
                    names = " and ".join(missing)
                    print(f"not saved: the {BOARD} is not found in {names}")
            elif (
                key in KEYS_QUIT
                or cv.getWindowProperty(window, cv.WND_PROP_VISIBLE) < 1
            ):
                break
            frames = read_frames(caps)
    finally:
        for cap in caps:
            cap.release()
        cv.destroyAllWindows()
    unit = "image(s)" if len(sides) == 1 else "pair(s)"
    print(f"Saved {saved} {unit} to " + " and ".join(f"{d}/" for d in dirs))


def draw_text(
    img: MatLike, text: str, line: int = 0, color: tuple[int, int, int] = GREEN
) -> None:
    """Draw `text` at the top left on line `line` (0 = top), with a black outline."""
    org, font, scale = (10, 30 + 30 * line), cv.FONT_HERSHEY_SIMPLEX, 0.7
    cv.putText(img, text, org, font, scale, (0, 0, 0), 4, cv.LINE_AA)
    cv.putText(img, text, org, font, scale, color, 2, cv.LINE_AA)
