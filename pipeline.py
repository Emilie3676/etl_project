import sys
import logging
sys.path.append(".")

from extractors.scraper import extraire_livres
from extractors.csv_extractor import lire_csv
from extractors.api_extractor import extraire_livres_api
from loaders.minio_loader import charger_dans_minio

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)


def run():
    log.info("=== DEBUT DU PIPELINE ETL ===")

    # EXTRACTION
    log.info("--- Etape 1 : Extraction ---")
    livres_web = extraire_livres(nb_pages=2)
    livres_csv = lire_csv("Books.csv")
    livres_api = extraire_livres_api(sujet="python", limite=20)

    log.info(f"Livres web : {len(livres_web)}")
    log.info(f"Livres CSV : {len(livres_csv)}")
    log.info(f"Livres API : {len(livres_api)}")

    # CHARGEMENT RAW dans MinIO
    log.info("--- Etape 2 : Chargement Raw dans MinIO ---")
    charger_dans_minio(livres_web, "raw", "livres_web/livres.csv")
    charger_dans_minio(livres_csv, "raw", "livres_csv/livres.csv")
    charger_dans_minio(livres_api, "raw", "livres_api/livres.csv")

    log.info("=== PIPELINE ETL TERMINE ===")


if __name__ == "__main__":
    run()


