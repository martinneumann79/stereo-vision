For a **dense point cloud**, call these in order.

This guide targets OpenCV 5.1.0, the latest stable release as of 2026-12-08, and links to its [Python tutorials](https://docs.opencv.org/5.1.0/d6/d00/tutorial_py_root.html) where available.

OpenCV's Python examples commonly use `import cv2 as cv`, so `cv.function()` in those examples corresponds to `cv2.function()` here. Shared API reference pages show the Python call signature under **Python:** beneath the C++ signature.

Do this once for a fixed camera setup; skip calibration if you already have the parameters:

| Step | OpenCV function | Purpose |
|---|---|---|
| 1. Detect calibration targets | `cv2.findChessboardCorners()` → `cv2.cornerSubPix()` | Locate checkerboard corners in calibration images. |
| 2. Calibrate | `cv2.calibrateCamera()` for each camera → `cv2.stereoCalibrate()` | Estimate camera intrinsics, distortion, and relative rotation/translation. |
| 3. Calculate rectification | `cv2.stereoRectify()` | Obtain `R1`, `R2`, `P1`, `P2`, and the reconstruction matrix `Q`. |
| 4. Build correction maps | `cv2.initUndistortRectifyMap()` for each camera | Prepare combined undistortion and rectification. |

For Python examples of corner detection, camera calibration, undistortion maps, and remapping, see the [Python camera calibration tutorial](https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html). The Python signatures for `stereoCalibrate()` and `stereoRectify()` are in the shared [calibration API reference](https://docs.opencv.org/5.1.0/d4/d93/group__calib.html) and [stereo API reference](https://docs.opencv.org/5.1.0/dd/d86/group__stereo.html), respectively.

Create a stereo matcher once with [`cv2.StereoSGBM_create()`](https://docs.opencv.org/5.1.0/dd/d86/group__stereo.html), then process each synchronized image pair:

| Step | Function | Purpose |
|---|---|---|
| 5. Correct images | `cv2.remap()` for each image | Apply the correction maps. |
| 6. Convert to grayscale | `cv2.cvtColor(..., cv2.COLOR_BGR2GRAY)` | Prepare images for matching. |
| 7. Compute disparity | `matcher.compute(left_gray, right_gray)` | Find horizontal displacement between corresponding pixels. |
| 8. Reconstruct points | `cv2.reprojectImageTo3D(disparity, Q)` | Produce an `H × W × 3` array of XYZ coordinates. |

For SGBM, convert the disparity before reconstruction:

```python
disparity = matcher.compute(left_gray, right_gray).astype(np.float32) / 16.0
xyz = cv2.reprojectImageTo3D(disparity, Q)
```

The division by 16 converts OpenCV’s fixed-point disparity to pixels. Filter invalid disparities and non-finite XYZ values to obtain your point cloud. See the `reprojectImageTo3D()` entry's **Python:** signature in the [stereo API reference](https://docs.opencv.org/5.1.0/dd/d86/group__stereo.html).

For a Python example of SGBM, 3D reprojection, and PLY export, see OpenCV's [stereo_match.py](https://github.com/opencv/opencv/blob/5.1.0/samples/python/stereo_match.py). Use the `Q` returned by `stereoRectify()` for your calibrated cameras; the sample constructs an illustrative `Q` using a guessed focal length.

A separate `cv2.undistort()` call is unnecessary in this pipeline.
