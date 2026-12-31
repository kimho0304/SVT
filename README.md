# SVT (Serial Video Transfer)

영상을 1비트 흑백 비트맵으로 바꿔 시리얼/Wi-Fi로 보내, 소형 디스플레이에서 재생한다.

## 구조

```
src/svt/                # 배포되는 단 하나의 루트 패키지
├── cli.py              # `svt` 명령: 장치 선택 + 공통 인자
├── devices.py          # 사용 가능한 장치 목록(등록소)
├── core/               # 장치와 무관한 공통 코드
│   ├── video.py        #   영상 읽기·재생 속도 동기화·1bpp 변환
│   ├── device.py       #   Device/Transport 인터페이스
│   └── streamer.py     #   `Th<임계값>` 핸드셰이크 전송 루프
├── uno/                # Arduino UNO + SSD1306 OLED (128x64, 시리얼)
└── esp32/              # ESP32 + TFT (320x240, Wi-Fi TCP)
arduino/Display.ino     # UNO 쪽 스케치
src/resources/          # 테스트용 영상 (git에는 올리지 않음)
```

장치마다 다른 것은 **전송 수단과 해상도뿐**이므로, 영상 변환과 전송 루프는 `core`에 한 번만
두고 각 장치 모듈은 `Device` 구현 하나만 제공한다.

## 사용법

```bash
uv sync

# Arduino UNO (SSD1306, 128x64)
svt uno bad_apple.mp4 --port /dev/ttyACM0

# ESP32 (TFT, 320x240)
svt esp32 Stronger.mp4 --host 192.168.0.42

svt --help          # 장치 목록
svt uno --help      # 장치별 옵션
python -m svt ...   # 설치 없이 실행
```

영상 인자는 경로를 그대로 쓰거나, `src/resources/` 안의 파일 이름만 적어도 된다
(`SVT_RESOURCES`로 디렉터리 변경 가능). 접속 정보는 환경변수로도 줄 수 있다:
`SVT_UNO_PORT`, `SVT_ESP32_HOST`.

## 장치 추가하기

1. `src/svt/<장치>/device.py`에 `Device`를 상속한 클래스를 만든다.
   `name`, `help`, `resolution`을 정의하고 `from_args()`와 `connect()`를 구현한다.
   `connect()`는 `read_line()`/`send()`를 가진 `Transport`를 내주면 된다.
2. `src/svt/devices.py`의 `DEVICES`에 추가한다. CLI 하위 명령은 자동으로 생긴다.

## 프로토콜

장치가 준비될 때마다 `Th<0-255>` 한 줄을 보내고, 호스트는 그 임계값으로 이진화한 프레임
한 장(UNO 1024바이트, ESP32 9600바이트)을 돌려준다. 그 외의 줄은 로그로 보고 무시한다.
호스트는 영상의 원래 재생 속도를 기준으로, 늦으면 프레임을 건너뛰고 빠르면 기다린다.
