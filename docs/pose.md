# Pose

`make pose-left` estimates the pose of the chessboard in each image in `data/single/left/`, as in the tutorial [Pose Estimation](https://docs.opencv.org/5.1.0/d7/d53/tutorial_py_pose.html). `cv.solvePnP` finds the board's rotation `rvec` and translation `tvec` from its corners and the camera's `mtx` and `dist` (from `make calibrate-left`). `cv.projectPoints` then draws a 3D axis at the board's first corner: X blue, Y green, Z red (toward the camera), each 3 squares (75 mm) long.

Keys: any key = next image, `c` = axis or cube, `s` = save to `data/single/left/pose/`, `q` or ESC = quit.

Example: `img_000.png: rotation 30.0 deg, translation [ 68.4 -85.5 686.5] mm`. The first corner is 69 cm in front of the camera, 7 cm right of the lens axis and 9 cm above it (y points down). The rotation is 0° when the board faces the camera squarely with its first corner at the top left. These are the same `rvecs` and `tvecs` that `calibrateCamera` found for this image.
