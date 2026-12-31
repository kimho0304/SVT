"""장치 종류와 무관한 전송 루프.

장치는 준비될 때마다 `Th<임계값>` 한 줄을 보내고, 호스트는 그 임계값으로 변환한
프레임 한 장을 돌려준다. UNO와 ESP32가 같은 규약을 쓴다.
"""
from __future__ import annotations

from svt.core.device import Device
from svt.core.video import VideoSource, to_bytes

THRESHOLD_PREFIX = b"Th"
PROGRESS_INTERVAL = 30


def stream(device: Device, video: VideoSource) -> int:
    """영상이 끝나거나 연결이 끊길 때까지 프레임을 보낸다. 보낸 프레임 수를 돌려준다."""
    resolution = device.resolution
    print(f"[{device.name}] {video.path.name} -> {resolution} ({resolution.frame_size} bytes/frame)")

    sent = 0
    with device.connect() as transport:
        print(f"[{device.name}] 연결됨.")
        while True:
            line = transport.read_line()
            if not line:
                print(f"[{device.name}] 연결이 끊어졌습니다.")
                break

            threshold = _parse_threshold(line)
            if threshold is None:
                continue

            frame = video.read_synced()
            if frame is None:
                print(f"[{device.name}] 영상이 끝났습니다.")
                break

            data = to_bytes(frame, threshold, resolution)
            if len(data) != resolution.frame_size:
                raise RuntimeError(f"프레임 크기가 맞지 않습니다: {len(data)} != {resolution.frame_size}")
            transport.send(data)
            sent += 1

            if sent % PROGRESS_INTERVAL == 0:
                mean = sent / video.elapsed if video.elapsed else 0.0
                print(f"전송: {sent} frames, 평균 {mean:.1f}fps, 임계값 {threshold}")

    print(f"[{device.name}] 총 {sent} 프레임 전송.")
    return sent


def _parse_threshold(line: bytes) -> int | None:
    """`Th123` 형태면 임계값을, 아니면(로그 등) None을 돌려준다."""
    line = line.strip()
    if line.startswith(THRESHOLD_PREFIX) and line[len(THRESHOLD_PREFIX):].isdigit():
        return int(line[len(THRESHOLD_PREFIX):])
    return None
