import cv2
import mediapipe as mp
import random
import time
import math

# -------------------- Camera --------------------
cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

# -------------------- Mediapipe --------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1)
mp_draw = mp.solutions.drawing_utils

# -------------------- Game Settings --------------------
snake = [(640, 360), (620, 360), (600, 360)]
direction = "RIGHT"
food = (random.randint(100, 1180), random.randint(100, 620))
score = 0

SPEED = 20
MOVE_DELAY = 0.12
last_move = time.time()

# Dead zone size (EASY CONTROL)
DEAD_ZONE = 80

opposite = {
    "UP": "DOWN",
    "DOWN": "UP",
    "LEFT": "RIGHT",
    "RIGHT": "LEFT"
}

# -------------------- Main Loop --------------------
while True:
    ret, frame = cap.read()
    frame = cv2.flip(frame, 1)
    h, w, _ = frame.shape

    cx, cy = w // 2, h // 2

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    # -------- Gesture Control --------
    if result.multi_hand_landmarks:
        hand = result.multi_hand_landmarks[0]
        index_tip = hand.landmark[8]

        fx, fy = int(index_tip.x * w), int(index_tip.y * h)

        dx = fx - cx
        dy = fy - cy

        if abs(dx) > DEAD_ZONE or abs(dy) > DEAD_ZONE:
            if abs(dx) > abs(dy):
                new_dir = "RIGHT" if dx > 0 else "LEFT"
            else:
                new_dir = "DOWN" if dy > 0 else "UP"

            if new_dir != opposite[direction]:
                direction = new_dir

        mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
        cv2.circle(frame, (fx, fy), 10, (0, 255, 0), -1)

    # -------- Move Snake --------
    if time.time() - last_move > MOVE_DELAY:
        last_move = time.time()

        x, y = snake[0]
        if direction == "UP":
            y -= SPEED
        elif direction == "DOWN":
            y += SPEED
        elif direction == "LEFT":
            x -= SPEED
        elif direction == "RIGHT":
            x += SPEED

        new_head = (x, y)
        snake.insert(0, new_head)

        if abs(x - food[0]) < 20 and abs(y - food[1]) < 20:
            score += 1
            food = (random.randint(100, 1180), random.randint(100, 620))
        else:
            snake.pop()

        if (x < 0 or x > 1280 or y < 0 or y > 720 or new_head in snake[1:]):
            cv2.putText(frame, "GAME OVER", (480, 350),
                        cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 4)
            cv2.putText(frame, f"Score: {score}", (520, 420),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
            cv2.imshow("Snake Game", frame)
            cv2.waitKey(3000)
            break

    # -------- Draw Snake --------
    for part in snake:
        cv2.rectangle(frame, part,
                      (part[0] + 18, part[1] + 18),
                      (0, 255, 0), -1)

    # -------- Draw Food --------
    cv2.circle(frame, food, 10, (0, 0, 255), -1)

    # -------- UI --------
    cv2.circle(frame, (cx, cy), DEAD_ZONE, (255, 255, 255), 2)
    cv2.putText(frame, f"Score: {score}", (40, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)

    cv2.imshow("Snake Game", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
