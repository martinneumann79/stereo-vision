# Stereo vision
Stereo vision, including
- [capture](docs/capture.md) (take synchronized image pairs from both cameras)
- [calibrate](docs/calibrate.md) (find each camera's intrinsics and lens distortion, and how the right camera is rotated and shifted relative to the left)
- [pose](docs/pose.md) (find where the chessboard is and how it is turned, and draw a 3D axis on it)
- [rectify](docs/rectify.md) (undistort and warp both images so matching points lie on the same row)
- [heatmap](docs/heatmap.md) (show the depth live, as colors)
- [disparity](docs/disparity.md) (calculate the sideways shift of each pixel between the images)
- [depth map](docs/depth-map.md) (convert disparity to depth, the distance along the camera's viewing direction)
- [point cloud](docs/point-cloud.md) (turn each depth-map pixel into a 3D point using the intrinsics)

The interesting parts are [physical setup](docs/physical-setup.md), [challenges](docs/challenges.md) and [findings](docs/findings.md).

## Prerequisites
- Ubuntu 26.04
- uv
- Python 3.13 (installed by uv)
- two Logitech C270 USB webcams
- printed chessboard for calibration

## Setup
```bash
git clone git@github.com:martinneumann79/stereo-vision.git
cd stereo-vision
make sync
```
## Commands

### Capture
Capture images from left, right and both cameras. These images are used for calibration steps below:
```bash
make capture-left
make capture-right
make capture-stereo
```
How to capture good images for calibration is explain [here](docs/capture.md#take-good-image-for-calibration).

Capture image pairs of any scene, with or without the chessboard, for the depth maps:
```bash
make capture-scene
```

### Calibrate
Use the image above to calibrate the left, right, and both cameras:
```bash
make calibrate-left
make calibrate-right
make calibrate-stereo
```
`calibrate-stereo` uses the results of `calibrate-left` and `calibrate-right`, so run those first.

How to tell if a calibration is good: [calibration analysis](docs/calibration-analysis.md).

### Analyze calibration
```bash
make analyze-calibration-left
make analyze-calibration-right
make analyze-calibration-stereo
```

### Pose
Show the pose of the chessboard (a 3D axis, or a cube) in the images of the left or right camera. It uses the results of `calibrate-left` and `calibrate-right`:
```bash
make pose-left
make pose-right
```

### Rectify
Rectify the image pairs, so that matching points lie on the same row. `rectify-stereo` uses the chessboard pairs, `rectify-scene` the scene pairs. Both use the results of `calibrate-stereo`:
```bash
make rectify-stereo
make rectify-scene
```

### Heatmap
Show the depth live as a heatmap: red = near, blue = far, black = no depth. It uses both cameras and the results of `calibrate-stereo`:
```bash
make heatmap
```

### Disparity
```bash
```

### Depth map
```bash
```

### Point cloud
```bash
```
