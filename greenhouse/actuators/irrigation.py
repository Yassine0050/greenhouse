# greenhouse/actuators/irrigation.py

"""
Actionneur Irrigation - Serre Intelligente

Objectif :
- Recevoir commandes MQTT (ON / OFF)
- Simuler l'irrigation
- Publier son état (retained)
- Utiliser QoS critique pour les commandes importantes
"""

# ==========================================================
# PERMETTRE IMPORT DU DOSSIER PARENT (greenhouse/)
# ==========================================================

import sys
sys.path.append('..')  # ajoute le dossier parent au PYTHONPATH

# ==========================================================
# IMPORTS
# ==========================================================

import time
import json
from datetime import datetime
import paho.mqtt.client as mqtt

from config import (
    BROKER_HOST,
    BROKER_PORT,
    BROKER_KEEPALIVE,
    QOS_CRITICAL,
    RETAIN_STATE,
    TOPICS
)

# ==========================================================
# ÉTAT INTERNE
# ==========================================================

irrigation_state = "OFF"  # État initial


# ==========================================================
# CALLBACK CONNEXION
# ==========================================================

def on_connect(client, userdata, flags, rc):
    """
    Appelé lors de la connexion au broker MQTT.
    """
    if rc == 0:
        print("✅ Irrigation connectée au broker MQTT")

        # Abonnement au topic de commande
        client.subscribe(
            TOPICS["actuators"]["irrigation"]["cmd"],
            qos=QOS_CRITICAL
        )

        print("📡 Abonné au topic commande irrigation")

        # Publier l'état initial (important si retained activé)
        publish_state(client)

    else:
        print("❌ Échec connexion MQTT")


# ==========================================================
# CALLBACK RÉCEPTION MESSAGE
# ==========================================================

def on_message(client, userdata, msg):
    """
    Appelé lorsqu'une commande est reçue.
    """
    global irrigation_state
    try:
        cmd = json.loads(msg.payload.decode('utf-8'))
        action = (cmd.get('action') or cmd.get('ACTION') or '').upper()

        print(f"\n📩 Commande reçue : {cmd}")

        if action not in ["ON", "OFF"]:
            print("⚠️ Commande invalide (utiliser ON ou OFF)")
            return

        if action != irrigation_state:
            irrigation_state = action
            simulate_irrigation(irrigation_state)
            publish_state(client)
        else:
            print("ℹ️ État déjà actif, aucune action")
    except Exception as e:
        print(f"❌ Erreur traitement commande: {e}")


# ==========================================================
# SIMULATION VISUELLE
# ==========================================================

def simulate_irrigation(state):
    """
    Simulation simple de l'irrigation.
    """
    if state == "ON":
        print("\n💧 Irrigation ACTIVÉE")
        print("🌱 Arrosage en cours...")
        time.sleep(1)
        print("💦 Eau distribuée aux plantes\n")
    else:
        print("\n🛑 Irrigation DÉSACTIVÉE")
        print("🌱 Arrosage arrêté\n")


# ==========================================================
# PUBLICATION ÉTAT (RETAINED)
# ==========================================================

def publish_state(client):
    payload = {
        "actuator_id": "IRRIGATION_01",
        "state": irrigation_state,
        "timestamp": datetime.now().isoformat()
    }

    client.publish(
        TOPICS["actuators"]["irrigation"]["state"],
        json.dumps(payload),
        qos=QOS_CRITICAL,
        retain=RETAIN_STATE
    )

    print(f"📤 État publié : {irrigation_state}")


# ==========================================================
# PROGRAMME PRINCIPAL
# ==========================================================

def main():
    """
    Initialise le client MQTT et démarre l'écoute.
    """

    client = mqtt.Client(client_id="irrigation_actuator")

    client.on_connect = on_connect
    client.on_message = on_message

    # Connexion au broker
    client.connect(
        BROKER_HOST,
        BROKER_PORT,
        BROKER_KEEPALIVE
    )

    print("🚀 Actionneur irrigation en attente de commandes...\n")

    # Boucle infinie MQTT
    client.loop_forever()


# ==========================================================
# POINT D’ENTRÉE
# ==========================================================

if __name__ == "__main__":
    main()