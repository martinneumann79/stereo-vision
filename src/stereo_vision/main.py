import argparse

from stereo_vision.calibrate import calibrate
from stereo_vision.capture import capture
from stereo_vision.pose import pose

CAMERAS = ("left", "right", "stereo")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="stereo-vision", description="Stereo vision pipeline."
    )
    commands = parser.add_subparsers(dest="command")

    capture_cmd = commands.add_parser(
        "capture", help="Capture images for calibration, or of any scene."
    )
    capture_cmd.add_argument(
        "camera",
        choices=(*CAMERAS, "scene"),
        help="stereo = both cameras, scene = both cameras, no chessboard needed",
    )
    capture_cmd.set_defaults(func=capture)

    calibrate_cmd = commands.add_parser(
        "calibrate", help="Calibrate camera(s) from captured images."
    )
    calibrate_cmd.add_argument("camera", choices=CAMERAS, help="stereo = both cameras")
    calibrate_cmd.set_defaults(func=calibrate)

    pose_cmd = commands.add_parser(
        "pose", help="Show the chessboard's pose (3D axis or cube) in captured images."
    )
    pose_cmd.add_argument("camera", choices=("left", "right"))
    pose_cmd.set_defaults(func=pose)

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return
    try:
        args.func(args.camera)
    except (RuntimeError, OSError) as e:
        # One line instead of a traceback, e.g. when a camera is not plugged in.
        raise SystemExit(f"error: {e}") from e
