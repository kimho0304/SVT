"""장치 모듈이 구현해야 하는 공통 인터페이스.

새 장치를 추가하려면 `svt/<장치>/` 패키지를 만들고 `Device`를 상속한 클래스를
`svt.devices.DEVICES`에 등록하면 된다. 나머지(인자 파싱, 전송 루프)는 공통 코드가 맡는다.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from argparse import ArgumentParser, Namespace
from contextlib import AbstractContextManager
from typing import ClassVar, Protocol

from svt.core.video import Resolution


class Transport(Protocol):
    """장치와 주고받는 양방향 바이트 통로."""

    def read_line(self) -> bytes:
        """장치가 보낸 한 줄. 연결이 끊기면 빈 바이트열."""
        ...

    def send(self, data: bytes) -> None:
        """프레임 한 장을 전부 보낸다."""
        ...


class Device(ABC):
    """`svt <이름>` 하위 명령 하나에 대응하는 출력 장치."""

    name: ClassVar[str]
    help: ClassVar[str]
    resolution: ClassVar[Resolution]

    @classmethod
    def add_arguments(cls, parser: ArgumentParser) -> None:
        """장치 전용 옵션을 등록한다. 필요한 장치만 재정의한다."""

    @classmethod
    @abstractmethod
    def from_args(cls, args: Namespace) -> Device:
        """파싱된 인자로 장치 인스턴스를 만든다."""

    @abstractmethod
    def connect(self) -> AbstractContextManager[Transport]:
        """연결을 열고 `Transport`를 내주는 컨텍스트 매니저."""
