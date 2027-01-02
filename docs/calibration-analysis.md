# Calibration analysis

How to tell if a calibration is good, step by step. A small [re-projection error](https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html) is not enough: it shows how well the model fits its own images, not whether its parameters are right. Example: on 2026-12-09, both cameras fit to 0.6 px, yet the baseline came out 18% too long.

Before you start, run `make calibrate-left`, `make calibrate-right` and `make calibrate-stereo`, and measure the distance between the two lenses with a ruler (119 mm here). The good values are rough guides. The examples are the numbers of 2026-12-09, when `make calibrate-*` still assumed a flat board. It no longer does, so the same images now give other numbers: see the [result of 2026-12-31](#result-on-2026-12-31).

Steps 2–6 and 8–10 use Python. Start `uv run python` in the project root and paste:

```python
import cv2 as cv
import numpy as np
from stereo_vision.calibrate import (
    board_points, corners_in, load_camera_calibration, load_stereo_calibration,
    read_image,
)
from stereo_vision.cameras import FRAME_SIZE as SIZE
from stereo_vision.images import (
    SCENE_DIR, SINGLE_DIR, STEREO_DIR, list_images, list_pairs,
)

OBJP = board_points()
```

## 1. Single cameras: the printed numbers

`make calibrate-left` and `make calibrate-right` print the error per image, the RMS, the camera matrix and the distortion.

- **RMS re-projection error:** below about 0.5 px, with no image far above the rest. Example: 0.63 and 0.62 px.
- **Board:** less than about 1 mm from flat. Example (2026-12-31): 2.7 and 2.9 mm.
- **fy / fx:** about 1.000, since the C270 has square pixels. Example: 1.012 and 1.028. Since 2026-12-31 it is always 1.
- **Principal point (cx, cy):** within some tens of px of the image center (640, 360). Example: left (621, 274), 86 px above the center.
- **fx of both cameras:** within about 1%, since they are the same model. Example: 1473 and 1363 px, 8% apart.

## 2. Single cameras: uncertainty and stability

`cv.calibrateCameraExtended` also returns σ, the standard deviation of each parameter. Calibrating again without one image shows how much a single image moves the result. This still assumes a flat board, so fx differs from `make calibrate-left` as long as the board is bent.

```python
left = corners_in(list_images(SINGLE_DIR / "left"))
obj = [OBJP] * len(left)
rms, K, d, rvecs, tvecs, sigma, _, _ = cv.calibrateCameraExtended(
    obj, left, SIZE, None, None
)
print("fx, fy, cx, cy:", K[0, 0], K[1, 1], K[0, 2], K[1, 2])
print("sigma:", sigma[:4].ravel())
fx = [
    cv.calibrateCamera(obj[1:], left[:i] + left[i + 1:], SIZE, None, None)[1][0, 0]
    for i in range(len(left))
]
print(f"fx without one image: {min(fx):.0f}..{max(fx):.0f} px")
```

Repeat with `"right"`.

- **σ:** below about 0.5% of fx and fy, a few px for cx and cy. Example: left fx 1473 ± 12 px (0.8%).
- **fx without one image:** moves by a few px. Example: left 1442..1490 px, right 1338..1448 px, so one image decides the focal length.

## 3. Single cameras: board poses and coverage

Seen straight on, a board twice as far away looks the same as through a lens with twice the focal length. Tilted, only one focal length keeps its right angles right, so the board must be tilted in different directions.

```python
for rvec in rvecs:
    n = cv.Rodrigues(rvec)[0][:, 2]  # the board's normal in camera coordinates
    n = -n if n[2] > 0 else n  # pointing toward the camera
    up_down = np.degrees(np.arctan2(-n[1], -n[2]))  # + = top edge farther away
    sideways = np.degrees(np.arctan2(-n[0], -n[2]))  # + = left edge farther away
    print(f"up/down {up_down:5.1f}°  sideways {sideways:5.1f}°")

pts = np.concatenate(left).reshape(-1, 2)
cells = {(int(x // 160), int(y // 120)) for x, y in pts}  # 8x6 cells of 160x120 px
print(f"corners in {len(cells)} of 48 cells")
```

- **Tilts:** both ways, up/down and sideways, by about 30–45°, at several distances. Example: the right camera's board was always tilted top-away (19..36°), and neither board more than 18° sideways.
- **Coverage:** corners in every cell. Example: 48 of 48 for both cameras.

## 4. Single cameras: an undistorted image

Undistort an image and look at its straight edges, such as a door frame or a shelf, especially near the borders.

```python
mtx, dist, *_ = load_camera_calibration("left")
img = read_image(list_images(SINGLE_DIR / "left")[0], SIZE)
cv.imwrite("data/undistorted.png", np.hstack([img, cv.undistort(img, mtx, dist)]))
```

Open `data/undistorted.png`: the original on the left, the undistorted image on the right. Repeat with `"right"`.

- **Straight edges:** straight, also near the borders. Example: the edges in the background look straight in both cameras. So the distortion fits, but this check can't see a wrong focal length.
- **Black border:** normal where undistortion moves pixels inward. A band much wider on one side means the distortion is off-center: check cx and cy (step 1). Example: the left image gets black only at the top and left.

## 5. Stereo: compare with the ruler

`make calibrate-stereo` prints the RMS, the rotation between the cameras, T and the baseline |T|. For two cameras side by side, T should be about (−baseline, 0, 0):

```python
mtx_l, dist_l, mtx_r, dist_r, R, T, _ = load_stereo_calibration()
t = T.ravel()
print(f"T is {np.degrees(np.arccos(abs(t[0]) / np.linalg.norm(t))):.1f}° off the x axis")
```

- **Baseline |T|:** within 1–2% of the ruler. Example: 140.5 mm against 119 mm (+18%).
- **T:** within 1–2° of the x axis. Example: T = (−129.7, −15.3, −51.9) mm, 22.6° off: the right camera sits 5 cm in front of the left one.
- **Rotation between the cameras:** a few degrees at most. Example: 4.3°.
- **RMS re-projection error:** below about 1 px. Example: 2.12 px.

## 6. Stereo: each pair alone

`cv.solvePnP` finds the board's pose in each camera, as in [pose](pose.md). The two poses give R and T for each pair alone, and all pairs should agree.

```python
for path_l, path_r in list_pairs(STEREO_DIR):
    found = corners_in([path_l, path_r])
    if len(found) < 2:
        continue
    _, rvec_l, tvec_l = cv.solvePnP(OBJP, found[0], mtx_l, dist_l)
    _, rvec_r, tvec_r = cv.solvePnP(OBJP, found[1], mtx_r, dist_r)
    R_i = cv.Rodrigues(rvec_r)[0] @ cv.Rodrigues(rvec_l)[0].T
    T_i = tvec_r - R_i @ tvec_l
    print(f"{path_l.name}: baseline {np.linalg.norm(T_i):.0f} mm, T {T_i.ravel().round()}")
```

- **Baseline of each pair:** within a few mm of each other. Example: 120..160 mm.

## 7. Rectification

`make rectify-stereo` (see [rectify](rectify.md)) prints how far each camera is turned, the rectified principal point and the row error of the board corners. It saves the pairs to `data/stereo/rectified/`.

- **Turn of each camera:** about 1–2°. Example: 23.0° and 22.7°.
- **Rectified principal point:** inside the image. Example: x = −98 px.
- **Row error:** below 0.5 px RMS. Example: 2.64 px, max 12.47 px.
- **Images:** each feature sits on the same green line in both halves.

## 8. Stereo: distance by tape measure

Hold the board still in front of the cameras, measure the distance from the left lens to the board's center with a tape measure, and take a pair with `make capture-scene`. Then triangulate the board corners:

```python
R1, R2, P1, P2, _, _, _ = cv.stereoRectify(mtx_l, dist_l, mtx_r, dist_r, SIZE, R, T)
path_l, path_r = list_pairs(SCENE_DIR)[-1]  # the newest scene pair
c_l, c_r = corners_in([path_l, path_r])
pts_l = cv.undistortPoints(c_l, mtx_l, dist_l, R=R1, P=P1).reshape(-1, 2).T
pts_r = cv.undistortPoints(c_r, mtx_r, dist_r, R=R2, P=P2).reshape(-1, 2).T
X = cv.triangulatePoints(P1, P2, pts_l, pts_r)
center = (X[:3] / X[3]).mean(axis=1)  # board center in mm, left camera at the origin
print(f"{path_l.name}: board center {np.linalg.norm(center):.0f} mm away")
```

- **Distance:** within 1–2% of the tape measure. Example: no pair measured yet. On the stereo pair img_013, the current calibration puts the board at 805 mm, the simpler model of step 9 at 760 mm. They are 6% apart, so a tape measure would show which one is wrong.

## 9. Find the cause: a simpler lens model

Calibrate each camera again with fewer parameters: k1, k2 only and fx = fy. If the results get plausible, the full model's extra parameters fitted noise.

```python
SIMPLE = cv.CALIB_FIX_K3 | cv.CALIB_ZERO_TANGENT_DIST | cv.CALIB_FIX_ASPECT_RATIO
cams = []
for side in ("left", "right"):
    cs = corners_in(list_images(SINGLE_DIR / side))
    rms, K, d, _, _ = cv.calibrateCamera(
        [OBJP] * len(cs), cs, SIZE, np.eye(3), None, flags=SIMPLE
    )
    print(f"{side}: RMS {rms:.2f} px, f {K[0, 0]:.0f} px, c ({K[0, 2]:.0f}, {K[1, 2]:.0f})")
    cams += [K, d]

pairs = [corners_in([l, r]) for l, r in list_pairs(STEREO_DIR)]
pairs = [p for p in pairs if len(p) == 2]
rms, *_, R, T, _, _ = cv.stereoCalibrate(
    [OBJP] * len(pairs), [p[0] for p in pairs], [p[1] for p in pairs], *cams, SIZE,
    flags=cv.CALIB_FIX_INTRINSIC,
)
print(f"stereo: RMS {rms:.2f} px, baseline {np.linalg.norm(T):.1f} mm, T {T.ravel().round(1)}")
```

Example: f 1388 and 1407 px, baseline 121.2 mm (+1.9%), T = (−120.6, −0.4, 11.8) mm. The row error of step 7 was 0.65 px with this model.

Don't keep this model, though: the good result was luck. Calibrating 15 times with randomly drawn images (some twice, some not at all) turned T by about −25° to +17°. The method used since 2026-12-31 stays between about −1.1° and −0.6°.

Why f matters so much: both cameras see the board at about the same size in pixels. A focal length 1% too short puts the board 1% closer, about 8 mm at 0.8 m, and turns T about 4° off the x axis.

## 10. Find the cause: the stereo images

Calibrate each camera on its stereo images alone. It should fit them about as well as its single-camera images.

```python
for side in ("left", "right"):
    cs = corners_in(list_images(STEREO_DIR / side))
    rms = cv.calibrateCamera([OBJP] * len(cs), cs, SIZE, np.eye(3), None, flags=SIMPLE)[0]
    print(f"{side} camera on its stereo images alone: RMS {rms:.2f} px")
```

Example: 1.55 and 1.67 px, against 0.72 and 0.76 px on the single-camera images (step 9). The pair fits about as well (1.76 px, step 9), so the timing between the cameras is not the main problem.

Is the board bent? `cv.calibrateCameraRO` also finds its shape:

```python
from stereo_vision.calibrate import LENS_MODEL, flatness

for side in ("left", "right"):
    cs = corners_in(list_images(STEREO_DIR / side))
    obj = [OBJP] * len(cs)
    flat = cv.calibrateCamera(obj, cs, SIZE, np.eye(3), None, flags=LENS_MODEL)[0]
    free, *_, board = cv.calibrateCameraRO(
        obj, cs, SIZE, 8, np.eye(3), np.zeros(5), flags=LENS_MODEL
    )
    bend = flatness(board.reshape(-1, 3))
    print(f"{side}: RMS {flat:.2f} px flat, {free:.2f} px bent by {bend:.1f} mm")
```

If the error drops a lot, it is bent. Example: from 1.55 to 0.19 px, with the paper arched by 4.5 mm.

## Result on 2026-12-09

Not good. The cause was the bent board: 2.7–2.9 mm in the single images, 4.5 mm in the stereo images. The calibration assumed a flat one, so the bend ended up in the focal lengths, p1, p2 and T.

cv-calibration had the same failure: baseline +18.5%, T 20.8° off the x axis. The simpler model fixed it there too (+1.3%, rows 0.63 px), but new images fixed it for good: its final calibration keeps the full model, with f 1408 and 1412 px and a baseline of 119.1 mm.

## Result on 2026-12-31

The same images, but `make calibrate-*` now finds the board's shape and gives both cameras the same focal length (see [calibrate](calibrate.md)):

| | 2026-12-09 | 2026-12-31 |
|---|---|---|
| Focal length, left and right | 1473 and 1363 px | 1439 and 1419 px |
| Baseline (ruler: 119 mm) | 140.5 mm | 119.1 mm |
| T off the x axis | 22.6° | 0.9° |
| Turn of each camera | 23° | 1.1° |
| Row error of the board corners | 2.64 px | 0.39 px |
| Row error of the background (median, SIFT matches) | 21 px | 0.5 px |

What is left is mostly hand motion: the rows of a whole pair are shifted by up to 0.75 px, because the cameras don't take their images at the same moment.

## Result on 2027-01-02

Good. New images with the pattern on an iPad, and `SQUARE_SIZE = 19.7`. With 20 mm, the baseline came out at 121.4 mm, because it grows directly with the square size.

| | 2026-12-31 | 2027-01-02 |
|---|---|---|
| Board from flat | 2.7–4.5 mm | 0.2 mm |
| Focal length, left and right | 1439 and 1419 px | 1422 and 1437 px |
| Stereo RMS | 1.71 px | 0.23 px |
| Baseline (ruler: 119 mm) | 119.1 mm | 119.5 mm |
| T off the x axis | 0.9° | 0.7° |
| Row error of the board corners | 0.39 px | 0.32 px |

Still open:

- A distance of 1 m, checked with a tape measure ([step 8](#8-stereo-distance-by-tape-measure)).
- The rows at 2–3 m, only roughly checked so far: about 0.5 px off, from few matches. Pairs at 1–1.5 m would help.
