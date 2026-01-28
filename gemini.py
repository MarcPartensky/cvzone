import cv2
from cvzone.HandTrackingModule import HandDetector
import subprocess
import time
import shutil
import os
import yaml

def load_config(config_path='config.yaml'):
    with open(config_path, 'r') as file:
        config = yaml.safe_load(file)
    return config

# --- CONFIGURATION ---
# Loaded from config.yaml
# WINDOW_NAME = "Hand Controller"
# CAM_ID = 0
# COOLDOWN = 1.5 
# DETECTION_CONFIDENCE = 0.8
# YDOTOOL_SOCKET = "/run/ydotoold/socket"

# Initialisation Caméra
# cap = cv2.VideoCapture(CAM_ID)
# cap.set(3, 1280)
# cap.set(4, 720)

# detector = HandDetector(detectionCon=DETECTION_CONFIDENCE, maxHands=1)
# last_trigger_time = 0

# --- FONCTIONS ---

def feedback(message):
    """Affiche l'action dans la console et tente une notif système"""
    print(f"🤖 ACTION: {message}")
    notify_bin = shutil.which("notify-send")
    if notify_bin:
        try:
            subprocess.Popen([notify_bin, "-u", "critical", "-r", "9999", "-t", "1000", "HandControl", message])
        except: pass

def tap_key(key_sequence, ydotool_socket):
    """
    Exécute ydotool en lui passant explicitement le chemin du socket
    défini dans la variable globale YDOTOOL_SOCKET.
    """
    try:
        # 1. On copie l'environnement actuel (pour garder le PATH, etc.)
        cmd_env = os.environ.copy()
        
        # 2. On injecte notre variable globale pour forcer le socket
        cmd_env["YDOTOOL_SOCKET"] = ydotool_socket
        
        # 3. On lance la commande avec cet environnement modifié
        subprocess.run(
            f"ydotool key {key_sequence}", 
            shell=True, 
            check=True, 
            env=cmd_env  # <-- C'est ici que la magie opère
        )
    except subprocess.CalledProcessError:
        print(f"❌ Erreur: ydotool a échoué via le socket '{ydotool_socket}'.")
    except FileNotFoundError:
        print("❌ Erreur: 'ydotool' introuvable dans le PATH.")

# --- BOUCLE PRINCIPALE ---

def main():
    config = load_config()

    WINDOW_NAME = config['window_name']
    CAM_ID = config['cam_id']
    COOLDOWN = config['cooldown']
    DETECTION_CONFIDENCE = config['detection_confidence']
    YDOTOOL_SOCKET = config['ydotool_socket']

    cap = cv2.VideoCapture(CAM_ID)
    cap.set(3, 1280)
    cap.set(4, 720)

    detector = HandDetector(detectionCon=DETECTION_CONFIDENCE, maxHands=1)
    last_trigger_time = 0

    print(f"✅ Contrôleur prêt. Socket configuré sur : {YDOTOOL_SOCKET}")

    while True:
        success, img = cap.read()
        if not success:
            print("❌ Erreur lecture caméra")
            break

        hands, img = detector.findHands(img, draw=True)

        if hands:
            hand = hands[0]
            lmList = hand['lmList']
            fingers = detector.fingersUp(hand)

            # Calcul distance Pouce-Index
            p4 = lmList[4][0:2]
            p8 = lmList[8][0:2]
            length_ok, _, _ = detector.findDistance(p4, p8, img)

            if time.time() - last_trigger_time > COOLDOWN:
                
                # 1. GESTE "OK" -> ENTER (Code 28)
                if length_ok < 60:
                    feedback("ENTER")
                    tap_key("28:1 28:0", YDOTOOL_SOCKET)
                    last_trigger_time = time.time()

                # 2. GESTE "V" -> CTRL+C
                elif fingers[1] == 1 and fingers[2] == 1 and fingers[3] == 0:
                    feedback("STOP (Ctrl+C)")
                    tap_key("29:1 46:1 46:0 29:0", YDOTOOL_SOCKET)
                    last_trigger_time = time.time()
                
                # 3. GESTE "INDEX" -> YES (y + Enter)
                elif fingers[1] == 1 and fingers[2] == 0 and fingers[3] == 0:
                    feedback("YES (y + Enter)")
                    tap_key("21:1 21:0", YDOTOOL_SOCKET) 
                    time.sleep(0.1)
                    tap_key("28:1 28:0", YDOTOOL_SOCKET)
                    last_trigger_time = time.time()

        cv2.imshow(WINDOW_NAME, img)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
