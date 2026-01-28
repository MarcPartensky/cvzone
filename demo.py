import cv2
from cvzone.HandTrackingModule import HandDetector
import subprocess
import time
import shutil

# --- CONFIGURATION ---
def get_window_size(default_w=960, default_h=540):
    try:
        from screeninfo import get_monitors
        m = get_monitors()[0]
        return m.width // 2, m.height // 2
    except:
        return default_w, default_h

target_w, target_h = get_window_size()

cap = cv2.VideoCapture(0)
cap.set(3, 1280)
cap.set(4, 720)

detector = HandDetector(detectionCon=0.8, maxHands=1)

# Variables
last_trigger_time = 0
COOLDOWN = 1.0  # Délai un peu plus court pour être réactif
NOTIFY_BIN = shutil.which("notify-send")
WINDOW_NAME = "Simple Gestures"

cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
cv2.resizeWindow(WINDOW_NAME, target_w, target_h)

def send_notification(message):
    if NOTIFY_BIN:
        try:
            # -r 9999 : on écrase la notif précédente
            subprocess.Popen([NOTIFY_BIN, "-u", "critical", "-r", "9999", "-t", "1500", "HandControl", message])
            print(f"🔔 {message}")
        except: pass

while True:
    success, img = cap.read()
    if not success: break

    hands, img = detector.findHands(img, draw=True)

    if hands:
        hand = hands[0]
        lmList = hand['lmList']
        
        # fingers : [Pouce, Index, Majeur, Annulaire, Auriculaire] (0 ou 1)
        fingers = detector.fingersUp(hand)
        
        # Distance pour le OK
        p4 = lmList[4][0:2] # Pouce
        p8 = lmList[8][0:2] # Index
        length_ok, _, _ = detector.findDistance(p4, p8, img)

        # --- LOGIQUE STRICTE ---
        
        # 1. GESTE "OK" (Prioritaire)
        # Si Pouce et Index sont très proches (< 40 pixels)
        if length_ok < 40:
            if time.time() - last_trigger_time > COOLDOWN:
                send_notification("👌 Geste OK détecté")
                last_trigger_time = time.time()
        
        # 2. GESTE "2 DOIGTS" (Victoire ✌️)
        # Index (1) et Majeur (2) LEVÉS. Annulaire (3) et Auriculaire (4) PLIÉS.
        # On ignore le pouce (fingers[0]) pour que ce soit plus facile.
        elif fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0 and fingers[4] == 0:
            if time.time() - last_trigger_time > COOLDOWN:
                send_notification("✌️ 2 Doigts")
                last_trigger_time = time.time()

        # 3. GESTE "1 DOIGT" (Index ☝️)
        # Index (1) LEVÉ. Majeur (2), Annulaire (3), Auriculaire (4) PLIÉS.
        elif fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0 and fingers[4] == 0:
            if time.time() - last_trigger_time > COOLDOWN:
                send_notification("☝️ 1 Doigt")
                last_trigger_time = time.time()

    cv2.imshow(WINDOW_NAME, img)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
