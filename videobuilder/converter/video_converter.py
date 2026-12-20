from collections.abc import Iterator
from pathlib import Path

import cv2
from numpy.random.mtrand import noncentral_chisquare

from videobuilder.converter.converter import Converter


class VideoInfo:
    def __init__(self, size: tuple[int, int], fps: float, frame_count: int) -> None:
        self.width = size[0],
        self.height = size[1],
        self.fps = fps
        self.frame_count = frame_count


class VideoConverter(Converter):
    """Converter for cv2 readable videos"""
    def __init__(self, video_path: str | Path | None = None) -> None:
        self.__path: Path | None = None
        if video_path is not None:
            self.set_path(video_path)

    def set_path(self, video_path: str | Path) -> None:
        """sets the path for the video to be converted."""
        self.__path = Path(video_path)
        if not self.__path.exists():
            raise FileNotFoundError(f"video in '{self.__path}' not found.")

    def __get_info(self, cap: cv2.VideoCapture) -> VideoInfo:
        return VideoInfo(
            size=(
                int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
                int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            ),
            fps = float(cap.get(cv2.CAP_PROP_FPS)),
            frame_count= int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        )
