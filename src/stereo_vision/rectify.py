"""Rectify the image pairs, so that matching points lie on the same row."""

import cv2 as cv
import numpy as np
from cv2.typing import MatLike, Rect

from stereo_vision.calibrate import load_stereo_calibration, read_image
from stereo_vision.chessboard import find_corners
from stereo_vision.images import SCENE_DIR, STEREO_DIR, list_pairs, save_frame

LINE_SPACING = 32  # px between the green lines
GREEN, RED = (0, 255, 0), (0, 0, 255)  # BGR


def rectify(pairs: str) -> None:
    """Rectify the stereo or scene pairs and save them side by side in rectified/."""
    folder = SCENE_DIR if pairs == "scene" else STEREO_DIR
    paths = list_pairs(folder)
    if not paths:
        raise RuntimeError(f"No pairs in {folder}/. Run `make capture-{pairs}` first.")
    mtx_l, dist_l, mtx_r, dist_r, R, T, size = load_stereo_calibration()
    # Defaults: alpha=-1 keeps about the cameras' focal length, and the flag
    # STEREO_ZERO_DISPARITY gives both the same principal point.
    R1, R2, P1, P2, _, roi_l, roi_r = cv.stereoRectify(
        mtx_l, dist_l, mtx_r, dist_r, size, R, T
    )
    maps_l = cv.initUndistortRectifyMap(mtx_l, dist_l, R1, P1, size, cv.CV_32FC1)
    maps_r = cv.initUndistortRectifyMap(mtx_r, dist_r, R2, P2, size, cv.CV_32FC1)
    f, cx, cy = P1[0, 0], P1[0, 2], P1[1, 2]
    baseline = -P2[0, 3] / P2[0, 0]  # P2[0, 3] = -baseline * f
    print(
        f"Rectified cameras: f {f:.1f} px, principal point ({cx:.1f}, {cy:.1f}) px, "
        f"baseline {baseline:.1f} mm"
    )
    print(f"Turned by: left {angle(R1):.2f} deg, right {angle(R2):.2f} deg")
    print("Rows of the board corners, left y - right y:")
    out_dir = folder / "rectified"
    all_rows = []
    for path_l, path_r in paths:
        img_l, img_r = read_image(path_l, size), read_image(path_r, size)
        rect_l = cv.remap(img_l, *maps_l, cv.INTER_LINEAR)
        rect_r = cv.remap(img_r, *maps_r, cv.INTER_LINEAR)
        _, corners_l = find_corners(img_l)
        _, corners_r = find_corners(img_r)
        if corners_l is None or corners_r is None:
            print(f"  {path_l.name}  board not found in both images")
        else:
            # With R and P, the corners move the way the maps move the pixels.
            y_l = cv.undistortPoints(corners_l, mtx_l, dist_l, R=R1, P=P1)[:, 0, 1]
            y_r = cv.undistortPoints(corners_r, mtx_r, dist_r, R=R2, P=P2)[:, 0, 1]
            all_rows.append(y_l - y_r)
            print(f"  {path_l.name}  {row_stats(y_l - y_r)}")
        index = int(path_l.stem.removeprefix("img_"))
        save_frame(draw_pair(rect_l, rect_r, roi_l, roi_r), out_dir, index)
    if all_rows:
        print(f"  all          {row_stats(np.concatenate(all_rows))}")
    print(f"Saved {len(paths)} pair(s) to {out_dir}/")


def draw_pair(rect_l: MatLike, rect_r: MatLike, roi_l: Rect, roi_r: Rect) -> MatLike:
    """Put both images side by side, frame the valid pixels red, add green lines."""
    canvas = np.hstack([rect_l, rect_r])
    width = rect_l.shape[1]
    for (x, y, w, h), dx in ((roi_l, 0), (roi_r, width)):
        cv.rectangle(canvas, (dx + x, y), (dx + x + w - 1, y + h - 1), RED, 2)
    for y in range(0, canvas.shape[0], LINE_SPACING):
        cv.line(canvas, (0, y), (canvas.shape[1] - 1, y), GREEN, 1)
    return canvas


def row_stats(rows: np.ndarray) -> str:
    """Return e.g. "RMS 0.44 px, max 1.81 px" for the row differences."""
    rms = np.sqrt(np.mean(np.square(rows)))
    return f"RMS {rms:.2f} px, max {np.abs(rows).max():.2f} px"


def angle(R: MatLike) -> float:
    """Return the rotation angle of R in degrees."""
    return float(np.degrees(np.linalg.norm(cv.Rodrigues(R)[0])))
