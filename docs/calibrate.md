# Calibrate

## One camera

`make calibrate-left` finds the chessboard in the images in `data/single/left/` and runs `cv.calibrateCamera`, as in the tutorial [Camera Calibration](https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html). It saves the camera matrix `mtx`, the distortion `dist`, the image `size`, the RMS re-projection error `rms` and the error of each image `errors` (for the images in `names`) to `data/single/left/single_calibration.npz`.

## Two cameras

`make calibrate-stereo` keeps each camera's `mtx` and `dist` and runs `cv.stereoCalibrate` on the pairs in `data/stereo/`. It finds the rotation `R` and translation `T` from the left camera to the right one, and saves them to `data/stereo/stereo_calibration.npz`, with the RMS `rms` and the left and right error of each pair `errors` (for the pairs in `names`).

Check the baseline `|T|` with a ruler. Example: `Baseline |T|: 119.1 mm` for the two C270, 119 mm apart.

## What is a good calibration
measure, rms

single 
stereo

how to