import requests
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

BASE_URL = "https://openlibrary.org/search.json"


def extraire_livres_api(sujet="python", limite=20):
    log.info(f"Appel API Open Library : sujet={sujet}, limite={limite}...")
    try:
        response = requests.get(
            BASE_URL,
            params={"q": sujet, "limit": limite},
            timeout=10
        )
        if response.status_code != 200:
            log.error(f"Erreur API : statut {response.status_code}")
            return []

        data = response.json()
        livres = []
        for doc in data.get("docs", []):
            livres.append({
                "titre":      doc.get("title", "Inconnu"),
                "auteur":     doc.get("author_name", ["Inconnu"])[0] if doc.get("author_name") else "Inconnu",
                "annee":      doc.get("first_publish_year", None),
                "langue":     doc.get("language", ["Inconnu"])[0] if doc.get("language") else "Inconnu",
                "source":     "api_openlibrary",
                "extrait_le": datetime.now().isoformat()
            })

        log.info(f"{len(livres)} livres extraits depuis l'API.")
        return livres

    except Exception as e:
        log.error(f"Erreur API : {e}")
        return []


if __name__ == "__main__":
    livres = extraire_livres_api(sujet="python", limite=5)
    for livre in livres:
        print(livre)


