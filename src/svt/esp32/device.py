"""Wi-Fi(TCP)로 ESP32의 TFT 디스플레이에 프레임을 보낸다."""
from __future__ import annotations

import os
import socket
from argparse import ArgumentParser, Namespace
from collections.abc import Iterator
from contextlib import contextmanager
from typing import IO

from svt.core.device import Device, Transport
from svt.core.video import Resolution

DEFAULT_PORT = 5000
DEFAULT_TIMEOUT = 10.0
HOST_ENV = "SVT_ESP32_HOST"


class SocketTransport:
    """TCP 소켓 위의 `Transport` 구현."""

    def __init__(self, sock: socket.socket, reader: IO[bytes]) -> None:
        self._socket = sock
        self._reader = reader

    def read_line(self) -> bytes:
        return self._reader.readline()

    def send(self, data: bytes) -> None:
        self._socket.sendall(data)


class Esp32Device(Device):
    name = "esp32"
    help = "Wi-Fi(TCP)로 ESP32 TFT에 전송"
    resolution = Resolution(320, 240)

    def __init__(self, host: str, port: int = DEFAULT_PORT, timeout: float = DEFAULT_TIMEOUT) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout

    @classmethod
    def add_arguments(cls, parser: ArgumentParser) -> None:
        parser.add_argument(
            "--host",
            default=os.environ.get(HOST_ENV),
            help=f"ESP32의 IPv4 주소 (환경변수 {HOST_ENV}로도 지정 가능)",
        )
        parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="TCP 포트 (기본 %(default)s)")
        parser.add_argument(
            "--timeout", type=float, default=DEFAULT_TIMEOUT, help="접속 타임아웃 초 (기본 %(default)s)"
        )

    @classmethod
    def from_args(cls, args: Namespace) -> Esp32Device:
        if not args.host:
            raise SystemExit(f"ESP32 주소가 필요합니다. --host 또는 환경변수 {HOST_ENV}를 지정하세요.")
        return cls(host=args.host, port=args.port, timeout=args.timeout)

    @contextmanager
    def connect(self) -> Iterator[Transport]:
        try:
            sock = socket.create_connection((self.host, self.port), timeout=self.timeout)
        except OSError as error:
            raise SystemExit(f"ESP32에 접속할 수 없습니다 ({self.host}:{self.port}): {error}") from error

        with sock:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            with sock.makefile("rb") as reader:
                yield SocketTransport(sock, reader)
