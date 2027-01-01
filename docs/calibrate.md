# Calibrate

## One camera

`make calibrate-left` finds the chessboard in the images in `data/single/left/` and calibrates the camera, as in the tutorial [Camera Calibration](https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html). It saves the camera matrix `mtx`, the distortion `dist`, the board's shape `board`, the image `size`, the RMS re-projection error `rms` and the error of each image `errors` (for the images in `names`) to `data/single/left/single_calibration.npz`.

Two things differ from the tutorial:

- **The board may be bent.** The tutorial's `cv.calibrateCamera` assumes a perfectly flat board. [`cv.calibrateCameraRO`](https://docs.opencv.org/5.1.0/d4/d93/group__calib.html) also finds the board's real shape. So all images must show the same board: don't mix images from before and after you glued it again.
- **A simpler lens**: fx = fy (square pixels) and no tangential distortion (p1 = p2 = 0).

Example: with the paper bent by about 3 mm, the tutorial's way gave 1473 and 1363 px for two cameras of the same model, this way 1439 and 1419 px. The output shows the bend, e.g. `Board: 2.7 mm from flat`. Aim for less than 1 mm.

## Two cameras

`make calibrate-stereo` keeps each camera's `mtx` and `dist`, but gives both the mean focal length: they are the same model, and 1% apart already tilts `T` by 4–5°. Then it runs `cv.stereoCalibrate` on the pairs in `data/stereo/`. It finds the rotation `R` and translation `T` from the left camera to the right one, and saves them to `data/stereo/stereo_calibration.npz`, with the RMS `rms` and the left and right error of each pair `errors` (for the pairs in `names`).

Check the baseline `|T|` with a ruler. Example: `Baseline |T|: 119.1 mm` for the two C270, 119 mm apart.

A high RMS with a good baseline points to a bent board, because this step assumes a flat one. Example: 1.71 px with the paper bent by 4.5 mm.

## What is a good calibration
measure, rms

single 
stereo

how to