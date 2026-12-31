# SVT (Serial Video Transfer)

**English** | [한국어](https://github.com/kimho0304/SVT/blob/main/README.ko.md)

Converts a video into 1-bit black-and-white bitmaps and streams them over serial/Wi-Fi to a small display.

## Directory layout

```
src/svt/                # root package
├── cli.py              # command entry point
├── devices.py          # list of available devices
├── core/               # shared code
│   ├── video.py        #   video reading, playback-rate sync, 1bpp conversion
│   ├── device.py       #   Device/Transport interfaces
│   └── streamer.py     #   `Th<threshold>` handshake streaming loop
├── uno/                # Arduino UNO + SSD1306 OLED (128x64, serial)
└── esp32/              # ESP32 + TFT (320x240, Wi-Fi TCP)
arduino/*.ino           # UNO sketches
src/resources/          # sample videos (not tracked by git)
```

The only things that differ per device are **the transport and the resolution**, so the video
conversion and the streaming loop live once in `core`, and each device module supplies a single
`Device` implementation.

## Usage

```bash
uv sync

# Arduino UNO (SSD1306, 128x64)
svt uno bad_apple.mp4 --port /dev/ttyACM0

# ESP32 (TFT, 320x240)
svt esp32 Stronger.mp4 --host 192.168.0.42

svt --help          # list of devices
svt uno --help      # per-device options
python -m svt ...   # run without installing
```

The video argument takes either a path as given or just a file name inside `src/resources/`
(change that directory with `SVT_RESOURCES`). Connection settings can also come from environment
variables: `SVT_UNO_PORT`, `SVT_ESP32_HOST`.

## Adding a device

1. Create a class in `src/svt/<device>/device.py` that inherits `Device`. Define `name`, `help`
   and `resolution`, then implement `from_args()` and `connect()`. `connect()` just has to hand
   back a `Transport` with `read_line()` and `send()`.
2. Add it to `DEVICES` in `src/svt/devices.py`. The CLI subcommand appears automatically.

## Protocol

The display sends `Th<0-255>`, the threshold it read from a B10K potentiometer, and the host
returns one frame binarized with that threshold (1024 bytes for UNO, 9600 bytes for ESP32).
The host follows the video's original playback rate: it skips frames when it falls behind and
waits when it runs ahead.
