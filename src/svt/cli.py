"""`svt` 명령 진입점. 장치 모듈을 골라 영상을 전송한다.

    svt uno   bad_apple.mp4 --port /dev/ttyACM0
    svt esp32 Stronger.mp4  --host 192.168.0.42
"""
from __future__ import annotations

import os
import sys
from argparse import ArgumentParser, Namespace
from pathlib import Path

from svt.core.streamer import stream
from svt.core.video import VideoSource
from svt.devices import DEVICES

RESOURCES_ENV = "SVT_RESOURCES"
DEFAULT_RESOURCES = Path(__file__).resolve().parent.parent / "resources"


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(prog="svt", description="영상을 시리얼 데이터로 바꿔 LCD/OLED에 재생한다.")
    subparsers = parser.add_subparsers(dest="device", metavar="장치", required=True)

    for device_cls in DEVICES:
        subparser = subparsers.add_parser(
            device_cls.name,
            help=f"{device_cls.help} ({device_cls.resolution})",
            description=device_cls.__doc__,
        )
        subparser.add_argument("video", help="영상 파일 경로 또는 resources/ 안의 파일 이름")
        device_cls.add_arguments(subparser)
        subparser.set_defaults(device_cls=device_cls)

    return parser


def resolve_video(value: str) -> Path:
    """주어진 경로를 그대로 쓰거나, 없으면 resources 디렉터리에서 찾는다."""
    candidates = [Path(value), resources_dir() / value]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    searched = ", ".join(str(candidate) for candidate in candidates)
    raise SystemExit(f"영상을 찾을 수 없습니다: {searched}")


def resources_dir() -> Path:
    """기본 영상 디렉터리. 환경변수 SVT_RESOURCES로 바꿀 수 있다."""
    override = os.environ.get(RESOURCES_ENV)
    return Path(override) if override else DEFAULT_RESOURCES


def run(args: Namespace) -> int:
    device = args.device_cls.from_args(args)
    with VideoSource(resolve_video(args.video)) as video:
        stream(device, video)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except KeyboardInterrupt:
        print("\n중단했습니다.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
