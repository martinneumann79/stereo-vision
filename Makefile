CLI := uv run stereo-vision

.PHONY: run sync
.PHONY: capture-left capture-right capture-stereo capture-scene
.PHONY: calibrate-left calibrate-right calibrate-stereo
.PHONY: analyze-calibration-left analyze-calibration-right analyze-calibration-stereo
.PHONY: pose-left pose-right
.PHONY: rectify-stereo rectify-scene
.PHONY: heatmap

sync:
	uv sync

run:
	$(CLI)

# Capture
capture-left:
	$(CLI) capture left

capture-right:
	$(CLI) capture right

capture-stereo:
	$(CLI) capture stereo

capture-scene:
	$(CLI) capture scene

# Calibrate
calibrate-left:
	$(CLI) calibrate left

calibrate-right:
	$(CLI) calibrate right

calibrate-stereo:
	$(CLI) calibrate stereo

# Analyze calibration
analyze-calibration-left:
	$(CLI) analyze-calibration left

analyze-calibration-right:
	$(CLI) analyze-calibration right

analyze-calibration-stereo:
	$(CLI) analyze-calibration stereo

# Pose
pose-left:
	$(CLI) pose left

pose-right:
	$(CLI) pose right

# Rectify
rectify-stereo:
	$(CLI) rectify stereo

rectify-scene:
	$(CLI) rectify scene

# Heatmap
heatmap:
	$(CLI) heatmap
