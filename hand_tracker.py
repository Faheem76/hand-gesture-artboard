import os
import time
import urllib.request

import cv2
import mediapipe as mp

MODEL_PATH = os.path.join(os.path.dirname(__file__), "hand_landmarker.task")
MODEL_URL  = (
    "https://storage.googleapis.com/mediapipe-models/"
    "hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"
)

# Landmark connections for skeleton overlay
_CONNECTIONS = [
    (0, 1), (1, 2),  (2, 3),  (3, 4),
    (0, 5), (5, 6),  (6, 7),  (7, 8),
    (0, 9), (9, 10), (10, 11),(11, 12),
    (0, 13),(13, 14),(14, 15),(15, 16),
    (0, 17),(17, 18),(18, 19),(19, 20),
    (5, 9), (9, 13), (13, 17),
]


class HandTracker:
    TIP_IDS = [4, 8, 12, 16, 20]

    def __init__(self):
        if not os.path.exists(MODEL_PATH):
            print("Downloading hand landmarker model (~7 MB) …")
            urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
            print("Model downloaded.\n")

        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=MODEL_PATH),
            num_hands=1,
            min_hand_detection_confidence=0.65,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
            running_mode=mp.tasks.vision.RunningMode.VIDEO,
        )
        self._detector   = mp.tasks.vision.HandLandmarker.create_from_options(options)
        self._results    = None
        self._start_time = time.time()

    def process(self, frame):
        rgb      = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts_ms    = int((time.time() - self._start_time) * 1000)
        self._results = self._detector.detect_for_video(mp_image, ts_ms)

    def get_positions(self, frame_shape):
        positions = {}
        if self._results and self._results.hand_landmarks:
            h, w = frame_shape[:2]
            for lm_id, lm in enumerate(self._results.hand_landmarks[0]):
                positions[lm_id] = (int(lm.x * w), int(lm.y * h))
        return positions

    def get_fingers_up(self, positions):
        if len(positions) < 21:
            return []
        fingers = []
        # Thumb: tip to the right of the knuckle in mirrored frame
        fingers.append(1 if positions[4][0] > positions[3][0] else 0)
        # Other four: tip above PIP joint (lower y = higher on screen)
        for tip in self.TIP_IDS[1:]:
            fingers.append(1 if positions[tip][1] < positions[tip - 2][1] else 0)
        return fingers

    def get_gesture(self, fingers):
        if not fingers:
            return "NONE"
        _, idx, mid, ring, pinky = fingers
        if idx == 1 and mid == 0 and ring == 0 and pinky == 0:
            return "DRAW"
        if idx == 1 and mid == 1 and ring == 0 and pinky == 0:
            return "SELECT"
        if all(f == 1 for f in fingers):
            return "OPEN"
        return "OTHER"

    def draw_skeleton(self, frame, positions):
        if not positions:
            return
        for a, b in _CONNECTIONS:
            if a in positions and b in positions:
                cv2.line(frame, positions[a], positions[b], (70, 70, 200), 1)
        for tip in self.TIP_IDS:
            if tip in positions:
                cv2.circle(frame, positions[tip], 5, (180, 180, 255), -1)
