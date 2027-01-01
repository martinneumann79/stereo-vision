"""Open the left and right cameras and read frames from them."""

import threading

import cv2 as cv
from cv2.typing import MatLike

# By USB port: /dev/videoN depends on the plug-in order, and /dev/v4l/by-id/
# can't tell the two C270 apart (same serial number).
CAMERAS = {
    "left": "/dev/v4l/by-path/pci-0000:03:00.4-usb-0:4:1.0-video-index0",
    "right": "/dev/v4l/by-path/pci-0000:03:00.3-usb-0:2:1.0-video-index0",
}
FRAME_SIZE = (1280, 720)
FPS = 30


def open_camera(side: str) -> cv.VideoCapture:
    """Open the camera at FRAME_SIZE and FPS."""
    cap = cv.VideoCapture(CAMERAS[side], cv.CAP_V4L2)
    if not cap.isOpened():
        raise RuntimeError(
            f"Cannot open camera {side} ({CAMERAS[side]}). "
            "Is it plugged into that USB port?"
        )
    width, height = FRAME_SIZE
    cap.set(cv.CAP_PROP_FRAME_WIDTH, width)
    cap.set(cv.CAP_PROP_FRAME_HEIGHT, height)
    cap.set(cv.CAP_PROP_FPS, FPS)
    if cap.get(cv.CAP_PROP_FPS) < FPS:
        # Uncompressed YUYV is too much for USB 2.0 at 720p (10 fps): try MJPG,
        # but keep YUYV if MJPG would make the frames smaller.
        size = frame_size(cap)
        first = cap.get(cv.CAP_PROP_FOURCC)
        cap.set(cv.CAP_PROP_FOURCC, cv.VideoWriter.fourcc(*"MJPG"))
        if frame_size(cap) != size:
            cap.set(cv.CAP_PROP_FOURCC, first)
        cap.set(cv.CAP_PROP_FPS, FPS)  # again: the format change set the old rate
    return cap


def frame_size(cap: cv.VideoCapture) -> tuple[int, int]:
    """Return the frame size (width, height)."""
    return int(cap.get(cv.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))


def video_mode(cap: cv.VideoCapture) -> str:
    """Return the pixel format and frame rate, e.g. "MJPG, 30 fps"."""
    fourcc = int(cap.get(cv.CAP_PROP_FOURCC)).to_bytes(4, "little").decode()
    return f"{fourcc}, {cap.get(cv.CAP_PROP_FPS):g} fps"


def read_frames(caps: list[cv.VideoCapture]) -> list[MatLike]:
    """Return one frame per camera, taken as close together in time as possible."""
    # grab() all cameras first (fast), then retrieve(), which decodes (slow).
    for cap in caps:
        if not cap.grab():
            raise RuntimeError("A camera did not deliver a frame.")
    frames = []
    for cap in caps:
        ok, frame = cap.retrieve()
        if not ok:
            raise RuntimeError("A camera did not deliver a frame.")
        frames.append(frame)
    return frames


def time_offset(cap_l: cv.VideoCapture, cap_r: cv.VideoCapture) -> float:
    """Return the left frame's timestamp minus the right one's, in ms."""
    return cap_l.get(cv.CAP_PROP_POS_MSEC) - cap_r.get(cv.CAP_PROP_POS_MSEC)


class LiveCamera:
    """Read a camera in its own thread and keep only the newest frame."""

    def __init__(self, side: str) -> None:
        self.cap = open_camera(side)
        # Ask now: from here on, only the thread uses the camera.
        self.size, self.mode = frame_size(self.cap), video_mode(self.cap)
        self.newest: tuple[MatLike, float] | None = None
        self.running = True
        self.changed = threading.Condition()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self) -> None:
        while self.running:
            ok, frame = self.cap.read()
            with self.changed:
                if ok:
                    self.newest = frame, self.cap.get(cv.CAP_PROP_POS_MSEC)
                else:
                    self.running = False
                self.changed.notify()

    def read(self) -> tuple[MatLike, float]:
        """Wait for a new frame, return it and its timestamp in ms."""
        with self.changed:
            self.changed.wait_for(lambda: self.newest or not self.running)
            if self.newest is None:
                raise RuntimeError("A camera did not deliver a frame.")
            newest, self.newest = self.newest, None
        return newest

    def close(self) -> None:
        """Stop the thread and release the camera."""
        self.running = False
        self.thread.join()
        self.cap.release()
