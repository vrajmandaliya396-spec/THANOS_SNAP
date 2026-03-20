import cv2
import mediapipe as mp
import random
import math

cap = cv2.VideoCapture(0)

mpHands = mp.solutions.hands
hands = mpHands.Hands()
mpDraw = mp.solutions.drawing_utils

circlePos = [(50, 50), (120, 50), (190, 50), (260, 50), (330, 50)]
particles = []

snap = False
snapTimer = 0

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    lmList = []
    targetPos = [(50, 50), (120, 50), (190, 50), (260, 50), (330, 50)]

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

            for id, lm in enumerate(handLms.landmark):
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lmList.append((id, cx, cy))

        if len(lmList) >= 21:

            # 👉 SNAP detection (thumb + index close)
            dist = math.hypot(
                lmList[4][1] - lmList[12][1],
                lmList[4][2] - lmList[12][2]
            )
            # print(dist)

            if dist < 40:
                snap = True
                snapTimer = 10

            # 👉 Back hand detection
            if lmList[4][1] > lmList[2][1]:

                points = [2, 5, 9, 13, 17]
                targetPos = [(lmList[p][1], lmList[p][2]) for p in points]



    # 👉 Smooth movement
    for i in range(5):
        cx, cy = circlePos[i]
        tx, ty = targetPos[i]

        cx = int(cx + (tx - cx) * 0.2)
        cy = int(cy + (ty - cy) * 0.2)
        circlePos[i] = (cx, cy)

        # ✨ Neon Glow
        for r in range(25, 5, -5):
            cv2.circle(img, (cx, cy), r, (25, 0, 255), 1)

        cv2.circle(img, (cx, cy), 8, (205, 100, 25), -1)

        # ✨ Particle trail
        particles.append([cx, cy, random.randint(-3, 3), random.randint(-3, 3), 10])

    # 👉 Draw particles
    for p in particles[:]:
        p[0] += p[2]
        p[1] += p[3]
        p[4] -= 1

        cv2.circle(img, (p[0], p[1]), 3, (255, 0, 255), -1)

        if p[4] <= 0:
            particles.remove(p)

    # ⚡ Energy beams (connect circles)
    for i in range(4):
        cv2.line(img, circlePos[i], circlePos[i+1], (255, 0, 255), 2)

    # 💥 SNAP EFFECT
    if snap:
        snapTimer -= 1

        cv2.putText(img, "SNAP!", (200, 200),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 255), 5)

        # flash effect
        img[:] = img * 0.5 + 100

        if snapTimer <= 0:
            snap = False

    cv2.imshow("THANOS EFFECT", img)


    if cv2.waitKey(1) == ord('q'):
        break