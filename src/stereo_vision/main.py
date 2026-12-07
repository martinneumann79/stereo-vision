import argparse

from stereo_vision.calibrate import calibrate
from stereo_vision.capture import capture

CAMERAS = ("left", "right", "stereo")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="stereo-vision", description="Stereo vision pipeline."
    )
    commands = parser.add_subparsers(dest="command")

    capture_cmd = commands.add_parser("capture", help="Capture images for calibration.")
    capture_cmd.add_argument("camera", choices=CAMERAS, help="stereo = both cameras")
    capture_cmd.set_defaults(func=capture)

    calibrate_cmd = commands.add_parser(
        "calibrate", help="Calibrate camera(s) from captured images."
    )
    calibrate_cmd.add_argument("camera", choices=CAMERAS, help="stereo = both cameras")
    calibrate_cmd.set_defaults(func=calibrate)

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return
    args.func(args.camera)
