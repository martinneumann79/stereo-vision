"""Find the chessboard corners, as in the tutorial "Camera Calibration":
https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html
"""

import cv2 as cv
from cv2.typing import MatLike

PATTERN = (9, 6)  # inner corners (columns, rows) of OpenCV's pattern.png
SQUARE_SIZE = 25.0  # mm, measured on the printout
# + FAST_CHECK: gives up early without a board, so the preview doesn't stall.
FLAGS = (
    cv.CALIB_CB_ADAPTIVE_THRESH + cv.CALIB_CB_NORMALIZE_IMAGE + cv.CALIB_CB_FAST_CHECK
)
CRITERIA = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)


def find_corners(img: MatLike) -> tuple[bool, MatLike | None]:
    """Return (found, corners): the 54 corners (x, y) as a (54, 2) array, or None."""
    gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
    found, corners = cv.findChessboardCorners(gray, PATTERN, None, FLAGS)
    if not found:
        return False, None
    window = (5, 5)
    zero_zone = (-1, -1)
    # Window (5, 5) = 11x11 px, not the tutorial's (11, 11): a bigger window reaches
    # into the neighbouring squares when they look small.
    corners = cv.cornerSubPix(gray, corners, window, zero_zone, CRITERIA)
    return True, corners
