"""Local defaults. Pinch distances are fractions of wrist-to-middle-knuckle length."""
from pathlib import Path

SCREEN_SMOOTHING = 5
POINT_DELAY = 0.12
PINCH_RATIO = 0.28
RELEASE_RATIO = 0.44
PICTURES = Path.home() / "Pictures"
MODEL = Path.home() / ".hand-gesture-control" / "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
MODEL_BYTES = 7819105
MODEL_SHA256 = "fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"
