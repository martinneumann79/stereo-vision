"""Show the depth that both cameras see as a live heatmap."""

import math
import time
from collections import deque

import cv2 as cv
import numpy as np
from cv2.typing import MatLike

from stereo_vision.calibrate import load_stereo_calibration
from stereo_vision.cameras import LiveCamera
from stereo_vision.capture import KEYS_QUIT, draw_text

NEAR, FAR = 400.0, 3000.0  # mm, the depths to search for
BLOCK = 5  # px, the size of the blocks to match
SCALE_WIDTH = 80  # px
WINDOW = "heatmap"
BLACK, WHITE = (0, 0, 0), (255, 255, 255)


def heatmap() -> None:
    """Show the left camera and the depth of its pixels, live. q or ESC quits."""
    mtx_l, dist_l, mtx_r, dist_r, R, T, size = load_stereo_calibration()
    # Half size: matching a pair then takes 25 ms instead of 330 ms.
    half = (size[0] // 2, size[1] // 2)
    R1, R2, P1, P2, _, roi_l, roi_r = cv.stereoRectify(
        mtx_l, dist_l, mtx_r, dist_r, size, R, T, newImageSize=half
    )
    maps_l = cv.initUndistortRectifyMap(mtx_l, dist_l, R1, P1, half, cv.CV_16SC2)
    maps_r = cv.initUndistortRectifyMap(mtx_r, dist_r, R2, P2, half, cv.CV_16SC2)
    # Outside these rows, the black borders of the rectified images give wrong matches.
    top = max(roi_l[1], roi_r[1])
    bottom = min(roi_l[1] + roi_l[3], roi_r[1] + roi_r[3])
    fB = float(-P2[0, 3])  # focal length (px) * baseline (mm)
    matcher = create_matcher(fB)
    scale = color_scale(half[1])
    cameras: list[LiveCamera] = []
    times: deque[float] = deque(maxlen=30)
    try:
        for side in ("left", "right"):
            camera = LiveCamera(side)
            cameras.append(camera)
            delivered = f"{camera.size[0]}x{camera.size[1]}"
            print(f"{side}: {delivered} px, {camera.mode}")
            if camera.size != size:
                raise RuntimeError(
                    f"The {side} camera delivers {delivered}, "
                    f"but the calibration is for {size[0]}x{size[1]}."
                )
        print("red = near, blue = far, black = no depth, q / ESC = quit")
        while True:
            (img_l, time_l), (img_r, time_r) = (camera.read() for camera in cameras)
            rect_l = cv.remap(img_l, *maps_l, cv.INTER_LINEAR)
            rect_r = cv.remap(img_r, *maps_r, cv.INTER_LINEAR)
            depth = depth_map(matcher, rect_l, rect_r, fB)
            depth[:top] = depth[bottom:] = 0
            colors = colorize(depth)
            draw_center(colors, depth)
            view = np.hstack([rect_l, colors, scale])
            times.append(time.perf_counter())
            fps = (len(times) - 1) / (times[-1] - times[0]) if len(times) > 1 else 0
            offset = time_l - time_r
            draw_text(view, f"{fps:.0f} fps | offset {offset:+.0f} ms | q quit")
            cv.imshow(WINDOW, view)
            key = cv.waitKey(1) & 0xFF
            if (
                key in KEYS_QUIT
                or cv.getWindowProperty(WINDOW, cv.WND_PROP_VISIBLE) < 1
            ):
                break
    finally:
        for camera in cameras:
            camera.close()
        cv.destroyAllWindows()


def create_matcher(fB: float) -> cv.StereoSGBM:
    """Return a matcher for the depths NEAR..FAR, using disparity = fB / depth."""
    min_disp = int(fB / FAR)
    num_disp = math.ceil((fB / NEAR - min_disp) / 16) * 16  # must be divisible by 16
    return cv.StereoSGBM.create(
        minDisparity=min_disp,
        numDisparities=num_disp,
        blockSize=BLOCK,
        P1=8 * BLOCK**2,
        P2=32 * BLOCK**2,
        disp12MaxDiff=1,
        uniquenessRatio=10,
        speckleWindowSize=100,
        speckleRange=2,
        mode=cv.StereoSGBM_MODE_SGBM_3WAY,
    )


def depth_map(
    matcher: cv.StereoSGBM, rect_l: MatLike, rect_r: MatLike, fB: float
) -> np.ndarray:
    """Return the depth in mm of each pixel of the rectified left image, 0 = none."""
    min_disp = matcher.getMinDisparity()
    # The matcher skips this many columns on the left, so add empty ones there.
    pad = min_disp + matcher.getNumDisparities()
    gray_l, gray_r = (
        cv.copyMakeBorder(
            cv.cvtColor(img, cv.COLOR_BGR2GRAY), 0, 0, pad, 0, cv.BORDER_CONSTANT
        )
        for img in (rect_l, rect_r)
    )
    # compute() returns 16 * disparity as integers.
    disparity = matcher.compute(gray_l, gray_r)[:, pad:].astype(np.float32) / 16
    # A match at x - disparity < 0 lies in the empty columns.
    x = np.arange(disparity.shape[1])
    valid = (disparity >= min_disp) & (disparity <= x)
    return np.divide(fB, disparity, out=np.zeros_like(disparity), where=valid)


def colorize(depth: np.ndarray) -> MatLike:
    """Return the depth as colors: near = red, far = blue, none = black."""
    near = np.clip((FAR - depth) / (FAR - NEAR) * 255, 0, 255).astype(np.uint8)
    colors = cv.applyColorMap(near, cv.COLORMAP_TURBO)
    colors[depth == 0] = 0
    return colors


def color_scale(height: int) -> MatLike:
    """Return a bar with the colors from NEAR (top) to FAR (bottom)."""
    depths = np.linspace(NEAR, FAR, height, dtype=np.float32)
    bar = colorize(depths[:, None].repeat(SCALE_WIDTH, axis=1))
    for depth in range(500, int(FAR), 500):
        y = int(np.searchsorted(depths, depth))
        put_label(bar, f"{depth / 1000:g} m", (8, y + 7))
    return bar


def draw_center(colors: MatLike, depth: np.ndarray) -> None:
    """Mark the center and write its depth, the median of the pixels around it."""
    y, x = depth.shape[0] // 2, depth.shape[1] // 2
    around = depth[y - 10 : y + 11, x - 10 : x + 11]
    known = around[around > 0]
    text = f"{np.median(known) / 1000:.2f} m" if known.size else "no depth"
    cv.drawMarker(colors, (x, y), WHITE, cv.MARKER_CROSS, 20, 2)
    put_label(colors, text, (x + 15, y - 10))


def put_label(img: MatLike, text: str, org: tuple[int, int]) -> None:
    """Write `text` at `org` in white, with a black outline."""
    font = cv.FONT_HERSHEY_SIMPLEX
    cv.putText(img, text, org, font, 0.6, BLACK, 4, cv.LINE_AA)
    cv.putText(img, text, org, font, 0.6, WHITE, 2, cv.LINE_AA)
