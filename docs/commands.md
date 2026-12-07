# Commands

Every command in the [README](../README.md) is a `make` target. Each target runs the `stereo-vision` CLI, which calls one Python function.

| Make target | Runs | Code |
|---|---|---|
| `make capture-left` | `uv run stereo-vision capture left` | `capture()` in [capture.py](../src/stereo_vision/capture.py) |
| `make capture-right` | `uv run stereo-vision capture right` | `capture()` in [capture.py](../src/stereo_vision/capture.py) |
| `make capture-stereo` | `uv run stereo-vision capture stereo` | `capture()` in [capture.py](../src/stereo_vision/capture.py) |
| `make calibrate-left` | `uv run stereo-vision calibrate left` | `calibrate()` in [calibrate.py](../src/stereo_vision/calibrate.py) |
| `make calibrate-right` | `uv run stereo-vision calibrate right` | `calibrate()` in [calibrate.py](../src/stereo_vision/calibrate.py) |
| `make calibrate-stereo` | `uv run stereo-vision calibrate stereo` | `calibrate()` in [calibrate.py](../src/stereo_vision/calibrate.py) |

Argument parsing lives in [main.py](../src/stereo_vision/main.py). Run `uv run stereo-vision --help` (or `make run`) to see the options.

## Status

All commands are placeholders. They print a message and do nothing else:

```
$ make capture-left
uv run stereo-vision capture left
[placeholder] capture left: not implemented yet
```

To implement a command, replace the body of its function.
