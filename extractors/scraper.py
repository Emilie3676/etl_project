"""
scraper.py — Extraction des livres depuis books.toscrape.com
"""
#pip install requests

import requests
from bs4 import BeautifulSoup
import json
import logging
from datetime import datetime

# ── Configuration du logging ────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

BASE_URL = "https://books.toscrape.com/catalogue/"

def extraire_livres(nb_pages=3):
    """
    Extrait les livres sur nb_pages pages du site.
    Retourne une liste de dictionnaires.
    """
    livres = []
    url = "https://books.toscrape.com/catalogue/page-1.html"

    for page in range(1, nb_pages + 1):
        log.info(f"Scraping page {page}...")

        response = requests.get(url, timeout=60)

        if response.status_code != 200:
            log.error(f"Erreur page {page} : statut {response.status_code}")
            break

        soup = BeautifulSoup(response.text, "lxml")
        articles = soup.find_all("article", class_="product_pod")

        for article in articles:
            titre = article.find("h3").find("a")["title"]
            prix  = article.find("p", class_="price_color").text.strip()
            note  = article.find("p", class_="star-rating")["class"][1]
            dispo = article.find("p", class_="instock availability").text.strip()

            livres.append({
                "titre": titre,
                "prix": prix,
                "note": note,
                "disponibilite": dispo,
                "extrait_le": datetime.now().isoformat()
            })

        # Passer à la page suivante
        suivant = soup.find("li", class_="next")
        if suivant:
            url = BASE_URL + suivant.find("a")["href"]
        else:
            log.info("Dernière page atteinte.")
            break

    log.info(f"{len(livres)} livres extraits au total.")
    return livres


if __name__ == "__main__":
    livres = extraire_livres(nb_pages=3)

    # Afficher les 3 premiers pour vérifier
    for livre in livres[:3]:
        print(json.dumps(livre, ensure_ascii=False, indent=2))