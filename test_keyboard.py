from pynput.keyboard import Controller, Key
import time

keyboard = Controller()

print("⚠️  CLIQUE VITE dans le terminal ! J'écris dans 3 secondes...")
time.sleep(3)

print("Tentative d'écriture...")
try:
    keyboard.type("Ca marche !")
    keyboard.tap(Key.enter)
    print("✅ Commande envoyée.")
except Exception as e:
    print(f"❌ Erreur : {e}")
