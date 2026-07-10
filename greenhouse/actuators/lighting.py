# greenhouse/actuators/lighting.py

"""
Actionneur Éclairage - Serre Intelligente

Fonctionnalités :
- Écoute les commandes MQTT ON / OFF
- Simule l'éclairage
- Publie son état (retained)
- Architecture orientée objet
"""

# ==========================================================
# PERMETTRE IMPORT DU DOSSIER PARENT
# ==========================================================

import sys
sys.path.append('..')

# ==========================================================
# IMPORTS
# ==========================================================

import paho.mqtt.client as mqtt
from datetime import datetime
import json
from config import (
    BROKER_HOST,
    BROKER_PORT,
    BROKER_KEEPALIVE,
    QOS_CRITICAL,
    RETAIN_STATE,
    TOPICS
)

# ==========================================================
# CLASSE LIGHTING ACTUATOR
# ==========================================================

class LightingActuator:

    def __init__(self):
        self.device_id = "LIGHTING_01"
        self.state = "OFF"

        self.client = mqtt.Client(client_id=self.device_id)
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    # ======================================================
    # CONNEXION MQTT
    # ======================================================

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print(f"✅ {self.device_id} connecté au broker MQTT")

            client.subscribe(
                TOPICS["actuators"]["lighting"]["cmd"],
                qos=QOS_CRITICAL
            )

            print("📡 Abonné au topic commande éclairage")

            # Publier état initial
            self.publish_state()
        else:
            print("❌ Échec connexion MQTT")

    # ======================================================
    # RÉCEPTION MESSAGE
    # ======================================================

    """def on_message(self, client, userdata, msg):
        payload = msg.payload.decode().strip().upper()
        print(f"\n📩 Commande reçue : {payload}")

        if payload not in ["ON", "OFF"]:
            print("⚠️ Commande invalide (utiliser ON ou OFF)")
            return

        if payload != self.state:
            self.state = payload
            self.execute_action()
            self.publish_state()
        else:
            print("ℹ️ État déjà actif")
    """
    def on_message(self, client, userdata, msg):
        try:
            cmd = json.loads(msg.payload.decode('utf-8'))
            action = (cmd.get('action') or cmd.get('ACTION') or '').upper()
            
            if action not in ["ON", "OFF"]:
                print("⚠️ Commande invalide (utiliser ON ou OFF)")
                return

            if action != self.state:
                self.state = action
                self.execute_action()
                self.publish_state()
            else:
                print("ℹ️ État déjà actif")
        except Exception as e:
            print(f"[{self.device_id}] Erreur traitement commande: {e}")
    # ======================================================
    # ACTION ÉCLAIRAGE
    # ======================================================

    def execute_action(self):
        if self.state == "ON":
            print("\n💡 ÉCLAIRAGE ALLUMÉ\n")
        else:
            print("\n🌙 Éclairage éteint\n")

    # ======================================================
    # PUBLICATION ÉTAT
    # ======================================================

    """def publish_state(self):
        self.client.publish(
            TOPICS["actuators"]["lighting"]["state"],
            self.state,
            qos=QOS_CRITICAL,
            retain=RETAIN_STATE
        )

        print(f"📤 État publié : {self.state}")
    """

    def publish_state(self):
        payload = {
            "actuator_id": self.device_id,
            "state": self.state,
            "timestamp": datetime.now().isoformat()
        }

        self.client.publish(
            TOPICS["actuators"]["lighting"]["state"],
            json.dumps(payload),  # ← JSON valide
            qos=QOS_CRITICAL,
            retain=RETAIN_STATE
        )

        print(f"📤 État publié : {self.state}")
    # ======================================================
    # DÉMARRAGE
    # ======================================================

    def start(self):
        self.client.connect(
            BROKER_HOST,
            BROKER_PORT,
            BROKER_KEEPALIVE
        )

        print("🚀 Actionneur éclairage en attente de commandes...\n")
        self.client.loop_forever()


# ==========================================================
# POINT D'ENTRÉE
# ==========================================================

if __name__ == "__main__":
    actuator = LightingActuator()
    actuator.start()