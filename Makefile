CLI := uv run stereo-vision

.PHONY: run sync
.PHONY: capture-left capture-right capture-stereo capture-scene
.PHONY: calibrate-left calibrate-right calibrate-stereo
.PHONY: pose-left pose-right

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

# Pose
pose-left:
	$(CLI) pose left

pose-right:
	$(CLI) pose right
