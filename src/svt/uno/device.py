"""시리얼(USB)로 Arduino UNO의 SSD1306 OLED에 프레임을 보낸다.

`arduino/UnoBoard.ino`와 짝을 이룬다. 스케치는 128x64 버퍼(1024바이트)를 쓰고
1,000,000 baud로 통신한다.
"""
from __future__ import annotations

import os
import time
from argparse import ArgumentParser, Namespace
from collections.abc import Iterator
from contextlib import contextmanager

import serial

from svt.core.device import Device, Transport
from svt.core.video import Resolution

DEFAULT_BAUD_RATE = 1_000_000
DEFAULT_TIMEOUT = 10.0
DEFAULT_SETTLE = 2.0
PORT_ENV = "SVT_UNO_PORT"


class SerialTransport:
    """시리얼 포트 위의 `Transport` 구현."""

    def __init__(self, port: serial.Serial) -> None:
        self._port = port

    def read_line(self) -> bytes:
        return self._port.readline()

    def send(self, data: bytes) -> None:
        self._port.write(data)
        self._port.flush()


class UnoDevice(Device):
    name = "uno"
    help = "시리얼(USB)로 Arduino UNO의 SSD1306 OLED에 전송"
    resolution = Resolution(128, 64)

    def __init__(
        self,
        port: str,
        baud_rate: int = DEFAULT_BAUD_RATE,
        timeout: float = DEFAULT_TIMEOUT,
        settle: float = DEFAULT_SETTLE,
    ) -> None:
        self.port = port
        self.baud_rate = baud_rate
        self.timeout = timeout
        self.settle = settle

    @classmethod
    def add_arguments(cls, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--port",
            default=os.environ.get(PORT_ENV),
            help=f"시리얼 포트 (예: /dev/ttyACM0, COM3. 환경변수 {PORT_ENV}로도 지정 가능)",
        )
        parser.add_argument(
            "--baud-rate", type=int, default=DEFAULT_BAUD_RATE, help="통신 속도 (기본 %(default)s)"
        )
        parser.add_argument(
            "--timeout", type=float, default=DEFAULT_TIMEOUT, help="읽기 타임아웃 초 (기본 %(default)s)"
        )
        parser.add_argument(
            "--settle",
            type=float,
            default=DEFAULT_SETTLE,
            help="포트를 연 뒤 보드 재부팅을 기다리는 초 (기본 %(default)s)",
        )

    @classmethod
    def from_args(cls, args: Namespace) -> UnoDevice:
        if not args.port:
            raise SystemExit(f"시리얼 포트가 필요합니다. --port 또는 환경변수 {PORT_ENV}를 지정하세요.")
        return cls(port=args.port, baud_rate=args.baud_rate, timeout=args.timeout, settle=args.settle)

    @contextmanager
    def connect(self) -> Iterator[Transport]:
        try:
            port = serial.Serial(self.port, self.baud_rate, timeout=self.timeout)
        except serial.SerialException as error:
            raise SystemExit(f"시리얼 포트를 열 수 없습니다 ({self.port}): {error}") from error

        with port:
            # 포트를 열면 UNO가 리셋되므로 setup()이 끝날 때까지 기다린다.
            if self.settle > 0:
                time.sleep(self.settle)
            port.reset_input_buffer()
            yield SerialTransport(port)
