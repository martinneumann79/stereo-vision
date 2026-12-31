"""Estimate the pose of the chessboard and draw it as a 3D axis or a cube.

Based on the tutorial "Pose Estimation":
https://docs.opencv.org/5.1.0/d7/d53/tutorial_py_pose.html
"""

import cv2 as cv
import numpy as np
from cv2.typing import MatLike

from stereo_vision.calibrate import board_points, load_camera_calibration, read_image
from stereo_vision.chessboard import SQUARE_SIZE, find_corners
from stereo_vision.images import SINGLE_DIR, list_images, save_frame

# The tutorial's axis and cube, 3 squares long. Negative z points toward the camera.
AXIS = np.array([[3, 0, 0], [0, 3, 0], [0, 0, -3]], np.float32) * SQUARE_SIZE
CUBE = (
    np.array(
        [
            [0, 0, 0],
            [0, 3, 0],
            [3, 3, 0],
            [3, 0, 0],
            [0, 0, -3],
            [0, 3, -3],
            [3, 3, -3],
            [3, 0, -3],
        ],
        np.float32,
    )
    * SQUARE_SIZE
)
BLUE, GREEN, RED = (255, 0, 0), (0, 255, 0), (0, 0, 255)  # BGR
KEY_SAVE, KEY_CUBE = ord("s"), ord("c")
KEYS_QUIT = (ord("q"), 27)  # 27 = ESC


def pose(side: str) -> None:
    """Show each image of `side` with the board's pose: an axis, or a cube (c)."""
    mtx, dist, size, _, _ = load_camera_calibration(side)
    folder = SINGLE_DIR / side
    images = list_images(folder)
    if not images:
        raise RuntimeError(f"No images in {folder}/. Run `make capture-{side}` first.")
    objp = board_points()
    window = f"pose {side}"
    show_cube = False
    print("any key = next image, c = axis / cube, s = save, q / ESC = quit")
    try:
        for path in images:
            img = read_image(path, size)
            _, corners = find_corners(img)
            if corners is None:
                print(f"{path.name}: no chessboard found, skipped")
                continue
            # Find the rotation and translation vectors.
            _, rvec, tvec = cv.solvePnP(objp, corners, mtx, dist)
            angle = np.degrees(np.linalg.norm(rvec))
            t = np.array2string(tvec.ravel(), precision=1, suppress_small=True)
            print(f"{path.name}: rotation {angle:.1f} deg, translation {t} mm")
            # Project the 3D points to the image plane.
            axis_pts, _ = cv.projectPoints(AXIS, rvec, tvec, mtx, dist)
            cube_pts, _ = cv.projectPoints(CUBE, rvec, tvec, mtx, dist)
            while True:
                if show_cube:
                    drawn = draw_cube(img.copy(), cube_pts)
                else:
                    drawn = draw_axis(img.copy(), corners, axis_pts)
                cv.imshow(window, drawn)
                key = cv.waitKey(0)
                if key == -1:  # waitKey(0) returns -1 only when the window was closed
                    return
                key &= 0xFF
                if key != KEY_CUBE:
                    break
                show_cube = not show_cube
            if key == KEY_SAVE:
                index = int(path.stem.removeprefix("img_"))
                saved = save_frame(drawn, folder / "pose", index)
                print(f"saved {saved}")
            elif key in KEYS_QUIT:
                return
    finally:
        cv.destroyAllWindows()


def draw_axis(img: MatLike, corners: MatLike, imgpts: MatLike) -> MatLike:
    """Draw the X (blue), Y (green) and Z (red) axis from the first corner."""
    corner = tuple(corners[0].ravel().astype("int32"))
    pts = imgpts.astype("int32")
    cv.line(img, corner, tuple(pts[0].ravel()), BLUE, 5)
    cv.line(img, corner, tuple(pts[1].ravel()), GREEN, 5)
    cv.line(img, corner, tuple(pts[2].ravel()), RED, 5)
    return img


def draw_cube(img: MatLike, imgpts: MatLike) -> MatLike:
    """Draw the cube: green floor, blue pillars, red top."""
    pts = imgpts.astype("int32").reshape(-1, 2)
    cv.drawContours(img, [pts[:4]], -1, GREEN, cv.FILLED)
    for i, j in zip(range(4), range(4, 8)):
        cv.line(img, tuple(pts[i]), tuple(pts[j]), BLUE, 3)
    cv.drawContours(img, [pts[4:]], -1, RED, 3)
    return img
