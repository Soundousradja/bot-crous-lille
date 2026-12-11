import os
import time
import requests

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

CROUS_URL = "https://trouverunlogement.lescrous.fr/api/fr/search/48"

PAYLOAD = {
    "idTool": 48,
    "need_aggregation": True,
    "page": 1,
    "pageSize": 24,
    "sector": None,
    "occupationModes": [],
    "location": [
        {"lon": 2.9679677, "lat": 50.6612596},
        {"lon": 3.125725, "lat": 50.6008264}
    ],
    "residence": None,
    "precision": 6,
    "equipment": [],
    "price": {"max": 10000000},
    "area": {"min": 0},
    "adaptedPmr": False,
    "toolMechanism": "flow"
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Content-Type": "application/json"
}

logements_vus = set()

def envoyer_notif(titre, lien):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    message = f"🏠 Logement CROUS disponible à Lille !\n\n{titre}\n🔗 {lien}"
    try:
        requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": message}, timeout=10)
    except Exception as e:
        print(f"Erreur d'envoi Telegram : {e}")

def verifier_crous():
    try:
        response = requests.post(CROUS_URL, json=PAYLOAD, headers=HEADERS, timeout=10)
        response.raise_for_status()
        data = response.json()

        logements = data.get("results", {}).get("items", [])

        if not logements:
            print(f"[{time.strftime('%H:%M:%S')}] Aucun logement disponible.")
            return

        for logement in logements:
            logement_id = logement.get("id")
            if logement_id and logement_id not in logements_vus:
                logements_vus.add(logement_id)
                titre = logement.get("label", "Logement CROUS")
                lien = f"https://trouverunlogement.lescrous.fr/tools/48/accommodations/{logement_id}"
                envoyer_notif(titre, lien)
                print(f"[{time.strftime('%H:%M:%S')}] Notification envoyée : {titre}")
    except Exception as e:
        print(f"[{time.strftime('%H:%M:%S')}] Erreur lors de la vérification : {e}")

if __name__ == "__main__":
    debut = time.time()
    while time.time() - debut < 270:
        verifier_crous()
        if time.time() - debut + 45 < 270:
            time.sleep(45)
        else:
            break
