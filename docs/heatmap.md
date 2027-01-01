# Heatmap

`make heatmap` shows the left camera and, next to it, the depth of each pixel as a color, live: red = near (0.4 m), blue = far (3 m), black = no depth. The number in the middle is the depth there. `q` or ESC quits.

For each pair of frames:

1. Rectify both images, as in [rectify](rectify.md), but to half size (640x360). At full size, matching takes 330 ms per pair instead of 25 ms.
2. [`cv.StereoSGBM`](https://docs.opencv.org/5.1.0/dd/d86/group__stereo.html) finds how far each left pixel is shifted in the right image, the disparity d.
3. Depth = f · B / d, with the focal length f and the baseline B. Example: 714.7 px · 119.1 mm / 85 px = 1001 mm.

Black or wrong:

- **Plain surfaces**, such as a white wall, look the same at every shift.
- **Nearer than 0.4 m or farther than 3 m** is not searched.
- **Near things at the left edge**: only the left camera sees them.
- **Moving things**: the cameras don't take their images at the same moment (`offset` in the window).
- **Almost everything**: the cameras have probably moved since `make calibrate-stereo`.
