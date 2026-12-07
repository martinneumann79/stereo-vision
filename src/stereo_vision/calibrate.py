"""Calibrate the stereo cameras."""


def calibrate(camera: str) -> None:
    """Calibrate from captured images.

    - left / right: intrinsics of one camera
      (focal length, optical center, lens distortion).
    - stereo: pose of the right camera relative to the left
      (rotation R, translation T).
    """
    print(f"[placeholder] calibrate {camera}: not implemented yet")
