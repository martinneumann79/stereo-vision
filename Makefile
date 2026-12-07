CLI := uv run stereo-vision

.PHONY: run sync
.PHONY: capture-left capture-right capture-stereo
.PHONY: calibrate-left calibrate-right calibrate-stereo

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

# Calibrate
calibrate-left:
	$(CLI) calibrate left

calibrate-right:
	$(CLI) calibrate right

calibrate-stereo:
	$(CLI) calibrate stereo
