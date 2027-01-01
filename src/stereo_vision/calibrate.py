"""Calibrate the stereo cameras.

Based on the tutorial "Camera Calibration":
https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html
"""

from pathlib import Path

import cv2 as cv
import numpy as np
from cv2.typing import MatLike

from stereo_vision.cameras import FRAME_SIZE
from stereo_vision.chessboard import PATTERN, SQUARE_SIZE, find_corners
from stereo_vision.images import SINGLE_DIR, STEREO_DIR, list_images, list_pairs

SINGLE_CALIBRATION_FILE = "single_calibration.npz"
STEREO_CALIBRATION_FILE = "stereo_calibration.npz"
MIN_IMAGES = 10  # the tutorial asks for at least 10
# fx = fy and p1 = p2 = 0. Left free, they fitted the board's bend instead of the lens.
LENS_MODEL = cv.CALIB_FIX_ASPECT_RATIO | cv.CALIB_ZERO_TANGENT_DIST


def calibrate(camera: str) -> None:
    """Calibrate one camera (left, right) or the pair (stereo) from captured images."""
    path = calibrate_stereo() if camera == "stereo" else calibrate_camera(camera)
    print(f"Saved {path}")


def calibrate_camera(side: str) -> Path:
    """Calibrate one camera from its images in data/single/<side>/."""
    folder = SINGLE_DIR / side
    images = list_images(folder)
    if not images:
        raise RuntimeError(f"No images in {folder}/. Run `make capture-{side}` first.")
    h, w = read_image(images[0]).shape[:2]
    size = (w, h)
    objpoints, imgpoints, names = [], [], []
    for path in images:
        found, corners = find_corners(read_image(path, size))
        if found:
            objpoints.append(board_points())
            imgpoints.append(corners)
            names.append(path.name)
        else:
            print(f"{path.name}: no chessboard found, skipped")
    if len(names) < 3:  # too few to find both the lens and the board's shape
        raise RuntimeError(
            f"The chessboard was found in {len(names)} image(s) in {folder}/, "
            "at least 3 are needed."
        )
    print(
        f"Chessboard found in {len(names)} of {len(images)} images "
        f"({size[0]}x{size[1]} px, squares {SQUARE_SIZE:g} mm)"
    )
    if len(names) < MIN_IMAGES:
        print(f"warning: use at least {MIN_IMAGES} images, or the result is unreliable")

    # RO ("release object") also finds the board's real shape: paper is never quite flat.
    # The first and the top right corner stay in place, so they set the scale.
    top_right = PATTERN[0] - 1
    ret, mtx, dist, rvecs, tvecs, board = cv.calibrateCameraRO(
        objpoints,
        imgpoints,
        size,
        top_right,
        np.eye(3),
        np.zeros(5),
        flags=LENS_MODEL,
    )
    board = board.reshape(-1, 3)

    print("Re-projection error per image:")
    errors = []
    for name, corners, rvec, tvec in zip(names, imgpoints, rvecs, tvecs):
        projected, _ = cv.projectPoints(board, rvec, tvec, mtx, dist)
        error = cv.norm(corners, projected.reshape(corners.shape), cv.NORM_L2SQR)
        errors.append(np.sqrt(error / len(corners)))
        print(f"  {name}  {errors[-1]:.2f} px")
    print(f"RMS re-projection error: {ret:.2f} px")
    print(f"Board: {flatness(board):.1f} mm from flat")
    print("Camera matrix (px):")
    print(np.array2string(mtx, precision=1, suppress_small=True))
    print("Distortion coefficients (k1 k2 p1 p2 k3):")
    print(np.array2string(dist.ravel(), precision=4))

    path = folder / SINGLE_CALIBRATION_FILE
    np.savez(
        path,
        mtx=mtx,
        dist=dist,
        rvecs=rvecs,
        tvecs=tvecs,
        board=board,
        size=np.array(size),
        rms=ret,
        names=np.array(names),
        errors=np.array(errors),
    )
    return path


def calibrate_stereo() -> Path:
    """Find R and T from the left to the right camera, using the data/stereo/ pairs."""
    mtx_l, dist_l, size, _, _ = load_camera_calibration("left")
    mtx_r, dist_r, size_r, _, _ = load_camera_calibration("right")
    if size_r != size:
        raise RuntimeError(
            f"The left camera was calibrated at {size[0]}x{size[1]}, "
            f"the right one at {size_r[0]}x{size_r[1]}."
        )
    pairs = list_pairs(STEREO_DIR)
    if not pairs:
        raise RuntimeError(
            f"No pairs in {STEREO_DIR}/. Run `make capture-stereo` first."
        )
    objpoints, imgpoints_l, imgpoints_r, names = [], [], [], []
    for path_l, path_r in pairs:
        found_l, corners_l = find_corners(read_image(path_l, size))
        found_r, corners_r = find_corners(read_image(path_r, size))
        if found_l and found_r:
            objpoints.append(board_points())
            imgpoints_l.append(corners_l)
            imgpoints_r.append(corners_r)
            names.append(path_l.name)
        else:
            print(f"{path_l.name}: chessboard not found in both images, skipped")
    if not names:
        raise RuntimeError(
            f"The chessboard was not found in any pair in {STEREO_DIR}/."
        )
    print(f"Chessboard found in both images of {len(names)} of {len(pairs)} pairs")
    if len(names) < MIN_IMAGES:
        print(f"warning: use at least {MIN_IMAGES} pairs, or the result is unreliable")

    # Same camera model, so one focal length for both: 1% apart tilts T by 4-5 deg.
    f_l, f_r = mtx_l[0, 0], mtx_r[0, 0]
    for mtx in (mtx_l, mtx_r):
        mtx[0, 0] = mtx[1, 1] = (f_l + f_r) / 2
    print(f"Focal length: left {f_l:.0f} px, right {f_r:.0f} px, both set to the mean")

    # R and T are output only. perViewErrors=None also returns each pair's error.
    ret, _, _, _, _, R, T, E, F, errors = cv.stereoCalibrate(
        objpoints,
        imgpoints_l,
        imgpoints_r,
        mtx_l,
        dist_l,
        mtx_r,
        dist_r,
        size,
        np.zeros((3, 3)),
        np.zeros((3, 1)),
        perViewErrors=None,
        flags=cv.CALIB_FIX_INTRINSIC,
    )

    print("Re-projection error per pair (left, right):")
    for name, (error_l, error_r) in zip(names, errors):
        print(f"  {name}  {error_l:.2f} px  {error_r:.2f} px")
    print(f"RMS re-projection error: {ret:.2f} px")
    angle = np.degrees(np.linalg.norm(cv.Rodrigues(R)[0]))
    print(f"Rotation between the cameras: {angle:.1f} deg")
    t = np.array2string(T.ravel(), precision=1, suppress_small=True)
    print(f"Translation T (mm): {t}")
    print(f"Baseline |T|: {np.linalg.norm(T):.1f} mm")

    path = STEREO_DIR / STEREO_CALIBRATION_FILE
    np.savez(
        path,
        mtx_left=mtx_l,
        dist_left=dist_l,
        mtx_right=mtx_r,
        dist_right=dist_r,
        R=R,
        T=T,
        E=E,
        F=F,
        size=np.array(size),
        rms=ret,
        names=np.array(names),
        errors=errors,
    )
    return path


def load_camera_calibration(
    side: str,
) -> tuple[
    np.ndarray, np.ndarray, tuple[int, int], np.ndarray, tuple[np.ndarray, np.ndarray]
]:
    """Return mtx, dist, image size (width, height), rms, names, errors of one camera."""
    path = SINGLE_DIR / side / SINGLE_CALIBRATION_FILE
    if not path.exists():
        raise RuntimeError(f"{path} does not exist. Run `make calibrate-{side}` first.")
    with np.load(path) as X:
        width, height = (int(v) for v in X["size"])
        return X["mtx"], X["dist"], (width, height), X["rms"], (X["names"], X["errors"])


def load_stereo_calibration() -> tuple[
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    tuple[int, int],
]:
    """Return mtx_l, dist_l, mtx_r, dist_r, R, T and the size (width, height)."""
    path = STEREO_DIR / STEREO_CALIBRATION_FILE
    if not path.exists():
        raise RuntimeError(f"{path} does not exist. Run `make calibrate-stereo` first.")
    with np.load(path) as X:
        width, height = (int(v) for v in X["size"])
        return (
            X["mtx_left"],
            X["dist_left"],
            X["mtx_right"],
            X["dist_right"],
            X["R"],
            X["T"],
            (width, height),
        )


def board_points() -> np.ndarray:
    """Return the 54 board corners (x, y, 0) in mm, so tvecs and T are in mm too."""
    cols, rows = PATTERN
    objp = np.zeros((cols * rows, 3), np.float32)
    objp[:, :2] = np.mgrid[0:cols, 0:rows].T.reshape(-1, 2) * SQUARE_SIZE
    return objp


def flatness(board: np.ndarray) -> float:
    """Return how thick a flat box around the corners must be, in mm (0 = flat)."""
    centered = board - board.mean(axis=0)
    normal = np.linalg.svd(centered)[2][2]  # the direction they vary least in
    return float(np.ptp(centered @ normal))


def corners_in(paths: list[Path], size: tuple[int, int] = FRAME_SIZE) -> list[MatLike]:
    """Return the corners of each image in which the chessboard is found."""
    found = [find_corners(read_image(p, size))[1] for p in paths]
    return [c for c in found if c is not None]


def read_image(path: Path, size: tuple[int, int] | None = None) -> np.ndarray:
    """Read an image and check its size: a calibration is valid for one size only."""
    img = cv.imread(str(path))
    if img is None:
        raise OSError(f"Could not read {path}.")
    h, w = img.shape[:2]
    if size is not None and (w, h) != size:
        raise RuntimeError(f"{path} is {w}x{h}, not {size[0]}x{size[1]}.")
    return img
