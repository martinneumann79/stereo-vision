# Capture

## Take good image for calibration

1. **Flat board:** glue the paper over its whole area onto something stiff, such as glass, MDF or acrylic. Taped at the edge, it arches. Example: 4.5 mm on 2026-12-09, which ruined the calibration.
2. **Right size:** 8 squares must measure 200 mm. If they are 1% off, every distance is 1% off.
3. **Single images** (`make capture-left`, `make capture-right`): about 20. Tilt the board by 30–45° in all four directions, change the distance, and bring it into every corner of the image.
4. **Pairs** (`make capture-stereo`): 15–20, with the board 0.4–1.5 m away and tilted too. Lean it on something and wait a second before SPACE: the cameras don't take their images at exactly the same moment, so a moving board is in two different places.
5. **Light:** bright and even, no reflections on the pattern.
6. **Don't move the cameras** after the pairs. `R` and `T` are only right as long as both stay where they are.

New images continue the old numbering. To start over, move the old ones away first: `mkdir data/2026-12-09 && mv data/single data/stereo data/2026-12-09/`
