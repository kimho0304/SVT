import sys

import numpy as np
import cv2
import time
import serial

H, W = 128, 64
BAUD_RATE = 1000000
filename='./resources/bad_apple.mp4'

def video_ready():
    video = cv2.VideoCapture(filename)
    if not video.isOpened():
        print("Video open failed.")
        sys.exit()
    print("Success to load the video.")
    return video

with serial.Serial(port="/dev/ttyACM0", baudrate=BAUD_RATE, timeout=1) as ser:
    vc = video_ready()
    time.sleep(2)
    print("---video info---")
    print("video height: ", vc.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("video width: ", vc.get(cv2.CAP_PROP_FRAME_WIDTH))
    print("number of frames: ", vc.get(cv2.CAP_PROP_FRAME_COUNT))
    print("---------------")

    cnt = 0
    th = 127
    while True:
        line = ser.readline().strip()
        if line.startswith(b'Th') and line[2:].isdigit():
            th = int(line[2:])
            #print("offset: ", cnt)
            cnt+=1
            ret, frame = vc.read()
            if not ret:
                print("Read end. Total frames: ", vc.get(cv2.CAP_PROP_POS_FRAMES))
                break
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) # 흑백 변환
            frame = cv2.resize(frame, (128, 64))
            #print(frame.shape)
            frame = (frame > th).reshape(8, 8, 128)
            frame = np.packbits(frame, axis=1, bitorder='little')
            #print(frame)
            data = frame.tobytes()
            #print(len(data))
            ser.reset_input_buffer()
            ser.write(data)
        #elif
        #else:
        #    print("dirty value read: ", line)





