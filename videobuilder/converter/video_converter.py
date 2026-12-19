from collections.abc import Iterator
from pathlib import Path

import cv2

from videobuilder.converter.converter import Converter


class VideoConverter(Converter):
    def __init__(
        self,
        video_path: str | Path,
        size: tuple[int, int] | None = None,
        fps: float | None = None,
    ) -> None:
        self.video_path = Path(video_path)
        self.size = size
        self.fps = fps
        if not self.video_path.exists():
            raise FileNotFoundError(f"Video file not found: {self.video_path}")

    def get_video_info(self) -> dict[str, int | float]:
        cap = cv2.VideoCapture(str(self.video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {self.video_path}")
        try:
            return {
                "width": int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                "height": int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
                "fps": float(cap.get(cv2.CAP_PROP_FPS)),
                "frame_count": int(cap.get(cv2.CAP_PROP_FRAME_COUNT)),
            }
        finally:
            cap.release()

    def get_converted(self) -> Iterator[bytes]:
        cap = cv2.VideoCapture(str(self.video_path))
        if not cap.isOpened():
            raise ValueError(f"Could not open video file: {self.video_path}")
        try:
            src_fps = float(cap.get(cv2.CAP_PROP_FPS))
            downsample = self.fps is not None and src_fps > 0 and self.fps < src_fps
            frame_interval = (src_fps / self.fps) if downsample and self.fps is not None else 1.0
            next_frame_idx = 0.0
            frame_idx = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if downsample:
                    if frame_idx + 1e-9 < next_frame_idx:
                        frame_idx += 1
                        continue
                    next_frame_idx += frame_interval

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                if self.size is not None:
                    rgb = cv2.resize(rgb, self.size, interpolation=cv2.INTER_AREA)

                yield rgb.tobytes()
                frame_idx += 1
        finally:
            cap.release()

    def save_frames(
        self,
        output_dir: str | Path,
        prefix: str = "frame",
        ext: str = ".rawrgb",
    ) -> list[Path]:
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        written: list[Path] = []
        for i, raw_bytes in enumerate(self.get_converted()):
            out_path = out_dir / f"{prefix}_{i:05d}{ext}"
            out_path.write_bytes(raw_bytes)
            written.append(out_path)
        return written
