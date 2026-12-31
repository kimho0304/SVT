"""영상을 1비트 비트맵 프레임으로 바꾸는 공통 기능."""
from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


@dataclass(frozen=True)
class Resolution:
    """장치 디스플레이의 픽셀 크기."""

    width: int
    height: int

    @property
    def frame_size(self) -> int:
        """한 프레임을 1bpp로 담았을 때의 바이트 수."""
        return self.width * self.height // 8

    def __str__(self) -> str:
        return f"{self.width}x{self.height}"


def to_bytes(frame: np.ndarray, threshold: int, resolution: Resolution) -> bytes:
    """BGR 프레임을 흑백 1bpp 비트맵 바이트열로 변환한다."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (resolution.width, resolution.height), interpolation=cv2.INTER_AREA)
    return np.packbits(small > threshold, axis=1).tobytes()


class VideoSource:
    """원래 재생 속도에 맞춰 프레임을 돌려주는 영상 리더.

    읽기가 늦으면 프레임을 건너뛰고, 빠르면 그만큼 기다린다.
    """

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self._capture = cv2.VideoCapture(str(self.path))
        if not self._capture.isOpened():
            raise SystemExit(f"영상을 열 수 없습니다: {self.path}")
        self.fps: float = self._capture.get(cv2.CAP_PROP_FPS) or 30.0
        self._index = 0
        self._start: float | None = None

    @property
    def elapsed(self) -> float:
        """첫 프레임을 읽은 뒤 흐른 시간(초)."""
        return 0.0 if self._start is None else time.monotonic() - self._start

    def read_synced(self) -> np.ndarray | None:
        """재생 시각에 맞는 다음 프레임. 영상이 끝나면 None."""
        if self._start is None:
            self._start = time.monotonic()

        target = int((time.monotonic() - self._start) * self.fps)
        while self._index < target and self._capture.grab():
            self._index += 1

        wait = self._start + self._index / self.fps - time.monotonic()
        if wait > 0:
            time.sleep(wait)

        ok, frame = self._capture.read()
        if not ok:
            return None
        self._index += 1
        return frame

    def release(self) -> None:
        self._capture.release()

    def __enter__(self):
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.release()
