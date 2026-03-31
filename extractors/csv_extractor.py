import pandas as pd
import logging
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)


def lire_csv(chemin_fichier):
    log.info(f"Lecture du fichier : {chemin_fichier}")
    try:
        df = pd.read_csv(chemin_fichier, encoding="latin-1", on_bad_lines="skip")

        # Garder uniquement les colonnes utiles
        df = df[["ISBN", "Book-Title", "Book-Author", "Year-Of-Publication", "Publisher"]]

        # Renommer les colonnes
        df.columns = ["isbn", "titre", "auteur", "annee", "editeur"]

        # Ajouter metadata
        df["source"]     = "csv"
        df["extrait_le"] = datetime.now().isoformat()

        log.info(f"{len(df)} lignes lues.")
        return df.to_dict(orient="records")

    except FileNotFoundError:
        log.error(f"Fichier introuvable : {chemin_fichier}")
        return []
    except Exception as e:
        log.error(f"Erreur : {e}")
        return []


if __name__ == "__main__":
    donnees = lire_csv("Books.csv")
    for ligne in donnees[:3]:
        print(ligne)


