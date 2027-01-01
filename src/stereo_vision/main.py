import argparse

from stereo_vision.analyze_calibration import analyze_calibration
from stereo_vision.calibrate import calibrate
from stereo_vision.capture import capture
from stereo_vision.heatmap import heatmap
from stereo_vision.pose import pose
from stereo_vision.rectify import rectify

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

    analyze_cmd = commands.add_parser(
        "analyze-calibration", help="Analyze how good a calibration is."
    )
    analyze_cmd.add_argument("camera", choices=CAMERAS, help="stereo = both cameras")
    analyze_cmd.set_defaults(func=analyze_calibration)

    pose_cmd = commands.add_parser(
        "pose", help="Show the chessboard's pose (3D axis or cube) in captured images."
    )
    pose_cmd.add_argument("camera", choices=("left", "right"))
    pose_cmd.set_defaults(func=pose)

    rectify_cmd = commands.add_parser(
        "rectify", help="Rectify image pairs, so matching points lie on the same row."
    )
    rectify_cmd.add_argument(
        "camera",
        choices=("stereo", "scene"),
        help="stereo = the chessboard pairs, scene = the scene pairs",
    )
    rectify_cmd.set_defaults(func=rectify)

    heatmap_cmd = commands.add_parser(
        "heatmap", help="Show a live heatmap of the depth, from both cameras."
    )
    heatmap_cmd.set_defaults(func=heatmap)

    args = parser.parse_args()
    if args.command is None:
        parser.print_help()
        return
    try:
        if "camera" in args:
            args.func(args.camera)
        else:
            args.func()
    except (RuntimeError, OSError) as e:
        # One line instead of a traceback, e.g. when a camera is not plugged in.
        raise SystemExit(f"error: {e}") from e
