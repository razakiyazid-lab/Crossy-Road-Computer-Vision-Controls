"""
Crossy Road Hand Gesture Controller (Swipe Version)
===================================================

Controls:
- Swipe hand UP             : Arrow Up    (move forward)
- Swipe hand DOWN           : Arrow Down  (move backward)
- Swipe hand LEFT           : Arrow Left  (move left)
- Swipe hand RIGHT          : Arrow Right (move right)
- Hold a fist for 1.5s      : LOCK / UNLOCK
- Press 'q'                 : Quit program
- Press 'h'                 : Show/hide instructions

Installation:
    pip install opencv-python mediapipe pyautogui numpy
"""

import collections
import math
import time

import cv2
import mediapipe as mp
import pyautogui


# ============================= CONFIGURATION =============================

CAM_INDEX = 0
CAM_W, CAM_H = 640, 480

# Lock settings
LOCK_HOLD_TIME = 1.5

# Swipe detection settings
SWIPE_THRESHOLD = 0.14   # Jarak minimal geser (skala 0.0 - 1.0 lebar/tinggi frame)
SWIPE_WINDOW = 0.25      # Rentang waktu maksimal untuk sebuah swipe (detik)
SWIPE_COOLDOWN = 0.35    # Jeda setelah swipe agar gerakan balik tidak terbaca

# Crossy Road keyboard controls
FORWARD_KEY = "up"
BACKWARD_KEY = "down"
LEFT_KEY = "left"
RIGHT_KEY = "right"

# Input settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.02

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

LEGEND = [
    "Swipe hand UP     : FORWARD (UP)",
    "Swipe hand DOWN   : BACKWARD (DOWN)",
    "Swipe hand LEFT   : LEFT",
    "Swipe hand RIGHT  : RIGHT",
    "Hold fist 1.5s    : LOCK / UNLOCK",
    "Q: Quit | H: Show/hide instructions",
]


# ================================ UTILITIES ================================

def dist(a, b):
    """Calculate the Euclidean distance between two landmarks."""
    return math.hypot(a.x - b.x, a.y - b.y)


def is_fist(pts):
    """Check if all fingertips are close to the wrist (closed fist)."""
    palm_size = dist(pts[0], pts[9]) + 1e-6
    tips = [8, 12, 16, 20]
    avg_dist = sum(dist(pts[tip], pts[0]) for tip in tips) / len(tips)
    return (avg_dist / palm_size) < 1.15


# ================================ STATE MANAGEMENT ================================

class State:
    def __init__(self):
        self.history = collections.deque()  # Menyimpan (timestamp, x, y)
        self.cooldown_until = 0.0
        self.last_swipe_text = "IDLE"
        self.last_swipe_time = 0.0

        self.locked = False
        self.fist_t0 = None
        self.lock_toggled = False

    def reset_history(self):
        self.history.clear()


# ================================ GESTURE PROCESSING ================================

def handle_one_hand(state, pts, now):
    # ---------------------- LOCK / UNLOCK ----------------------
    if is_fist(pts):
        state.reset_history()
        if state.fist_t0 is None:
            state.fist_t0 = now

        if now - state.fist_t0 >= LOCK_HOLD_TIME and not state.lock_toggled:
            state.locked = not state.locked
            state.lock_toggled = True
        return "LOCKED" if state.locked else "HOLDING FIST..."
    else:
        state.fist_t0 = None
        state.lock_toggled = False

    if state.locked:
        state.reset_history()
        return "LOCKED"

    # ---------------------- TRACK PALM CENTER ----------------------
    cx, cy = pts[9].x, pts[9].y

    # Jika masih dalam cooldown, jangan deteksi swipe dulu
    if now < state.cooldown_until:
        state.reset_history()
        return state.last_swipe_text

    # Tambahkan posisi sekarang & buang posisi yang lebih tua dari SWIPE_WINDOW
    state.history.append((now, cx, cy))
    while state.history and (now - state.history[0][0] > SWIPE_WINDOW):
        state.history.popleft()

    # ---------------------- SWIPE DETECTION ----------------------
    if len(state.history) >= 2:
        _, old_x, old_y = state.history[0]
        dx = cx - old_x
        dy = cy - old_y
        distance = math.hypot(dx, dy)

        if distance >= SWIPE_THRESHOLD:
            if abs(dx) > abs(dy):
                direction = "RIGHT" if dx > 0 else "LEFT"
                key = RIGHT_KEY if dx > 0 else LEFT_KEY
            else:
                direction = "DOWN" if dy > 0 else "UP"
                key = BACKWARD_KEY if dy > 0 else FORWARD_KEY

            pyautogui.press(key)

            state.last_swipe_text = f"SWIPE: {direction}"
            state.last_swipe_time = now
            state.cooldown_until = now + SWIPE_COOLDOWN
            state.reset_history()

    # Kembalikan label ke IDLE setelah 0.5 detik supaya layar bersih
    if now - state.last_swipe_time < 0.5:
        return state.last_swipe_text
    return "READY (SWIPE)"


# ================================ MAIN PROGRAM ================================

def main():
    cap = cv2.VideoCapture(CAM_INDEX, cv2.CAP_DSHOW)

    if not cap.isOpened():
        print("ERROR: Unable to open webcam. Check CAM_INDEX or camera permissions.")
        return

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAM_W)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAM_H)

    state = State()
    show_help = True
    prev_time = time.time()

    try:
        with mp_hands.Hands(
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        ) as hands:

            while True:
                ok, frame = cap.read()

                if not ok:
                    print("WARNING: Failed to read a frame from the webcam.")
                    break

                frame = cv2.flip(frame, 1)
                h, w, _ = frame.shape

                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb)
                now = time.time()

                hand_landmarks = result.multi_hand_landmarks or []

                for hand in hand_landmarks:
                    mp_draw.draw_landmarks(
                        frame,
                        hand,
                        mp_hands.HAND_CONNECTIONS
                    )

                if len(hand_landmarks) == 1:
                    pts = hand_landmarks[0].landmark
                    mode = handle_one_hand(state, pts, now)

                    # Gambar jejak garis swipe di layar
                    if len(state.history) >= 2:
                        points = [(int(px * w), int(py * h)) for _, px, py in state.history]
                        for i in range(1, len(points)):
                            cv2.line(frame, points[i - 1], points[i], (0, 255, 255), 3)
                        cv2.circle(frame, points[-1], 6, (0, 255, 0), -1)
                else:
                    state.reset_history()
                    state.fist_t0 = None
                    state.lock_toggled = False
                    mode = "LOCKED" if state.locked else "NO HAND"

                # ---------------- HUD / SCREEN INFORMATION ----------------
                fps = 1.0 / max(now - prev_time, 1e-6)
                prev_time = now

                status_color = (0, 0, 255) if state.locked else (0, 255, 0)

                cv2.putText(
                    frame, f"Mode: {mode}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.75, status_color, 2
                )

                cv2.putText(
                    frame, f"FPS: {int(fps)}", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2
                )

                if show_help:
                    start_y = h - (len(LEGEND) * 22) - 10
                    for i, line in enumerate(LEGEND):
                        cv2.putText(
                            frame, line, (10, start_y + i * 22),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.43, (255, 255, 255), 1
                        )

                cv2.imshow("Crossy Road - Hand Gesture Controller", frame)

                key = cv2.waitKey(1) & 0xFF
                if key == ord("q"):
                    break
                elif key == ord("h"):
                    show_help = not show_help

    except KeyboardInterrupt:
        print("\nProgram stopped by the user.")

    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()