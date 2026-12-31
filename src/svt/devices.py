"""사용 가능한 출력 장치 목록.

새 장치를 추가할 때 여기에 한 줄만 등록하면 CLI 하위 명령이 자동으로 생긴다.
"""
from __future__ import annotations

from svt.core.device import Device
from svt.esp32 import Esp32Device
from svt.uno import UnoDevice

DEVICES: tuple[type[Device], ...] = (UnoDevice, Esp32Device)

__all__ = ["DEVICES"]
