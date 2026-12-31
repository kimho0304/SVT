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

with serial.Serial(port="COM3", baudrate=BAUD_RATE, timeout=1) as ser:
    vc = video_ready()
    time.sleep(2)
    print("---video info---")
    print("video height: ", vc.get(cv2.CAP_PROP_FRAME_HEIGHT))
    print("video width: ", vc.get(cv2.CAP_PROP_FRAME_WIDTH))
    print("number of frames: ", vc.get(cv2.CAP_PROP_FRAME_COUNT))
    print("---------------")

    cnt = 0 # 현재 프레임 번호
    th = 127 # 프레임의 흑백 임계값
    while True:
        line = ser.readline().strip()
        if line.startswith(b'Th') and line[2:].isdigit():
            th = int(line[2:]) # 보드로부터 송신한 임계값 갱신
            #print("offset: ", cnt)
            cnt+=1
            ret, frame = vc.read() # 프레임 정보 추출
            if not ret:
                print("Read end. Total frames: ", vc.get(cv2.CAP_PROP_POS_FRAMES))
                break
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY) # 흑백 변환
            frame = cv2.resize(frame, (128, 64)) # 지정된 해상도로 프레임 축소
            #print(frame.shape)
            frame = (frame > th).reshape(8, 8, 128) # 설정된 임계값으로 프레임 흑백 변환
            frame = np.packbits(frame, axis=1, bitorder='little') # 프레임 압축
            #print(frame)
            data = frame.tobytes() # 바이트로 직렬화
            #print(len(data))
            ser.reset_input_buffer() # 잔여 버퍼 초기화
            ser.write(data) # 보드에 프레임 데이터 송신
        #elif
        #else:
        #    print("dirty value read: ", line)





