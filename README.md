# Stereo vision
Stereo vision, including
- [capture](docs/capture.md) (get images from the cameras)
- [calibration](docs/calibrate.md) (calculate the asdf)
- [rectify](docs/rectify.md) (asdf)
- [disparity](docs/disparity.md) (asdf)
- [depth map](docs/depth-map.md) (adf)
- [point cloud](docs/point-cloud.md) (create 3D points from depth map)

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

### Calibrate
Use the image above to calibrate the left, right, and both cameras:
```bash
make calibrate-left
make calibrate-right
make calibrate-stereo
```

### Rectify
```bash
```

### Disparity
```bash
```

### Depth map
```bash
```

### Visualize
```bash
```
