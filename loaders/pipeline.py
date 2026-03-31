import sys
import json
import logging
sys.path.append(".")

from extractors.scraper import extraire_livres
from extractors.sql_extractor import lire_sql
from loaders.minio_loader import charger_dans_minio

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

SQL_CONFIG = {
    "host": "127.0.0.1",
    "port": 5433,
    "user": "etl_user",
    "password": "etl_password",
    "dbname": "etl_db",
    "connect_timeout": 5
}

def run():
    log.info("=== DEBUT DU PIPELINE ETL ===")

    # EXTRACTION
    log.info("--- Etape 1 : Extraction ---")
    livres = extraire_livres(nb_pages=2)
    produits = lire_sql("SELECT * FROM products;", SQL_CONFIG)
    log.info(f"Livres extraits : {len(livres)}")
    log.info(f"Produits extraits : {len(produits)}")

    # CHARGEMENT RAW
    log.info("--- Etape 2 : Chargement Raw ---")
    charger_dans_minio(livres,   "raw", "livres/livres.csv")
    charger_dans_minio(produits, "raw", "produits/produits.csv")

    log.info("=== PIPELINE ETL TERMINE ===")

if __name__ == "__main__":
    run()


