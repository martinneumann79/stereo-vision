# Stereo vision
Stereo vision, including
- [capture](docs/capture.md) (take synchronized image pairs from both cameras)
- [calibration](docs/calibrate.md) (find each camera's intrinsics and lens distortion, and how the right camera is rotated and shifted relative to the left)
- [rectify](docs/rectify.md) (undistort and warp both images so matching points lie on the same row)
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

### Rectify
```bash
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
