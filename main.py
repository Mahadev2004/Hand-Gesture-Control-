"""Local webcam controls. Default to a practice preview without desktop input."""
import argparse
import hashlib
import math
import os
import tempfile
import time
import urllib.request

import config
from actions import Desktop
from gestures import AutoHands, HandMouse
from orb_hands import OrbHands
from swipes import Swipe, pose

WINDOW = "Hand Gesture Control"
EDGES = [(0,1),(0,5),(5,9),(9,13),(13,17),(17,0)] + [
    (i,i+1) for i in range(1,21) if i % 4
]


def model_bytes():
    path = config.MODEL
    if path.is_file():
        data = path.read_bytes()
    else:
        print("Downloading MediaPipe hand model for first use...")
        with urllib.request.urlopen(config.MODEL_URL, timeout=60) as response:
            data = response.read(config.MODEL_BYTES + 1)
    if len(data) != config.MODEL_BYTES or hashlib.sha256(data).hexdigest() != config.MODEL_SHA256:
        raise ValueError(f"Invalid model. Check your network or remove {path} and retry.")
    if not path.is_file():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name, path)
    return data


class Controls:
    def __init__(self, mode):
        self.mode = mode
        self.tracker = {'auto': AutoHands, 'mouse': HandMouse, 'swipes': Swipe, 'core': OrbHands}[mode]()
        self.yaw = self.pitch = 0.0
        self.zoom = 1.0

    def update(self, hands, aspect, now):
        if self.mode == 'core':
            # OrbHands mirrors the original camera coordinates internally.
            event = self.tracker.update(hands)
            if event and event[0] == 'SPIN':
                self.yaw += 5 * event[1]
                self.pitch += 5 * event[2]
            elif event and event[0] == 'ZOOM':
                self.zoom = max(0.4, min(1.8, self.zoom * event[1]))
            return None
        points = [((1-x)*aspect,y) for x,y in hands[0][1]] if len(hands)==1 else []
        if self.mode == 'swipes':
            action = self.tracker.feed(pose(points), now)
            return 'DO '+action if action else None
        return self.tracker.feed(points, aspect, now)


def draw_core(cv, frame, controls):
    h,w = frame.shape[:2]
    s,c = math.sin(controls.pitch), math.cos(controls.pitch)
    radius = min(w,h)*0.23*controls.zoom
    for i in range(-8,9):
        lat = math.pi*i/18
        for j in range(36):
            lon = math.tau*j/36 + controls.yaw
            x = math.cos(lat)*math.cos(lon)
            y = math.sin(lat)
            z = math.cos(lat)*math.sin(lon)
            depth = y*s + z*c
            point = (round(w/2+radius*x),round(h/2+radius*(y*c-z*s)))
            cv.circle(frame,point,3 if depth>0 else 1,(230,round(165+80*depth),65),-1)


def camera(cv, index):
    for i in ([index] if index is not None else [0,1,2]):
        cap = cv.VideoCapture(i)
        if cap.isOpened():
            cap.set(cv.CAP_PROP_BUFFERSIZE,1)
            return cap
        cap.release()
    raise RuntimeError("No working camera. Check camera permissions or try --camera 1.")


def preview(cv, mp, detector, args):
    controls = Controls(args.mode)
    desktop = Desktop() if args.live and args.mode != 'core' else None
    cap = camera(cv,args.camera)
    label = 'Ready'
    previous = 0
    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError("Camera stopped.")
            stamp = max(previous+1,time.monotonic_ns()//1000000)
            previous = stamp
            image = mp.Image(image_format=mp.ImageFormat.SRGB,data=cv.cvtColor(frame,cv.COLOR_BGR2RGB))
            result = detector.detect_for_video(image,stamp)
            frame = cv.flip(frame,1)
            h,w = frame.shape[:2]
            hands = []
            for side, hand in zip(result.handedness,result.hand_landmarks):
                points = [(p.x,p.y) for p in hand]
                hands.append((side[0].category_name,points))
                dots = [(round((1-x)*w),round(y*h)) for x,y in points]
                for a,b in EDGES:
                    cv.line(frame,dots[a],dots[b],(120,210,100),2)
                for point in dots:
                    cv.circle(frame,point,4,(255,225,100),-1)
            event = controls.update(hands,w/h,stamp/1000)
            if args.mode == 'core':
                draw_core(cv,frame,controls)
                label = 'Pinch to spin | two pinches to zoom'
            elif event:
                label = event.removeprefix('DO ')
                if desktop:
                    label = desktop.apply(event) or label
            elif not hands:
                label = 'Waiting for hand'
            mode = 'LIVE' if desktop else 'PREVIEW'
            cv.rectangle(frame,(0,0),(w,66),(28,23,18),-1)
            for y,text in [(24,f'{mode} / {args.mode}    P: pause or activate    Esc: quit'),(51,label)]:
                cv.putText(frame,text,(10,y),cv.FONT_HERSHEY_SIMPLEX,.52,(235,245,220),1,cv.LINE_AA)
            cv.imshow(WINDOW,frame)
            key = cv.waitKey(1) & 255
            if key in (27,ord('q')) or cv.getWindowProperty(WINDOW,cv.WND_PROP_VISIBLE)<1:
                break
            if desktop and desktop.windows and desktop.api.GetAsyncKeyState(27)&0x8000:
                break
            if key in (ord('p'),ord('P')) and args.mode!='core':
                if desktop:
                    desktop.release()
                    desktop = None
                else:
                    desktop = Desktop()
                controls = Controls(args.mode)
                label = 'Ready'
    finally:
        try:
            if desktop:desktop.release()
        finally:
            cap.release()
            cv.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=['auto','swipes','mouse','core'],default='auto')
    parser.add_argument('--camera',type=int)
    parser.add_argument('--live',action='store_true',help='Start with desktop controls enabled')
    parser.add_argument('--check',action='store_true',help='Check the model without using the webcam')
    args = parser.parse_args()
    import cv2 as cv
    import mediapipe as mp
    import numpy as np
    from mediapipe.tasks.python import vision
    options = vision.HandLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_buffer=model_bytes()),
        running_mode=vision.RunningMode.VIDEO,num_hands=2,
        min_hand_detection_confidence=.65,min_tracking_confidence=.65)
    with vision.HandLandmarker.create_from_options(options) as detector:
        if args.check:
            image = mp.Image(image_format=mp.ImageFormat.SRGB,data=np.zeros((320,480,3),dtype=np.uint8))
            detector.detect_for_video(image,1)
            print("Hand model ready")
        else:
            preview(cv,mp,detector,args)


if __name__=='__main__':
    main()
