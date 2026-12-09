# Rectify

`make rectify-stereo` turns both images of each pair in `data/stereo/` so that a point lies on the same row in both. [`cv.stereoRectify`](https://docs.opencv.org/5.1.0/dd/d86/group__stereo.html) takes `R` and `T` from `make calibrate-stereo` and returns the turn of each camera (`R1`, `R2`) and the new cameras (`P1`, `P2`). `cv.initUndistortRectifyMap` and `cv.remap` then undistort and turn the images, as the remapping in the tutorial [Camera Calibration](https://docs.opencv.org/5.1.0/dc/dbb/tutorial_py_calibration.html) does, but with `R1`, `P1` (`R2`, `P2`) instead of `None` and the new camera matrix.

It saves each pair side by side to `data/stereo/rectified/`, with a green line every 32 px and a red frame around the valid pixels. A point should lie on the same green line in both halves. `make rectify-scene` does the same for the pairs in `data/stereo/scene/`.

For each pair with the chessboard, it prints how far the corners are off their row (left y − right y). Example: `img_013.png  RMS 0.62 px, max 1.77 px`. Aim for an RMS below about 0.5 px. With the cameras side by side, each should turn only a few degrees: `Turned by: left 22.99 deg` points to a bad calibration.
