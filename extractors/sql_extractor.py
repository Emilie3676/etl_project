import psycopg
import logging
import traceback
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)


def lire_sql(requete, config):
    log.info("Connexion a PostgreSQL...")
    try:
        conn = psycopg.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=config["password"],
            dbname=config["dbname"],
            connect_timeout=config.get("connect_timeout", 10)
        )
        cursor = conn.cursor()
        cursor.execute(requete)
        colonnes = [desc[0] for desc in cursor.description]
        lignes = cursor.fetchall()
        resultats = []
        for ligne in lignes:
            enregistrement = dict(zip(colonnes, ligne))
            enregistrement["source"] = "sql"
            enregistrement["extrait_le"] = datetime.now().isoformat()
            resultats.append(enregistrement)
        log.info(f"{len(resultats)} enregistrements extraits.")
        cursor.close()
        conn.close()
        return resultats
    except Exception as e:
        log.error(f"Erreur SQL : {e}")
        traceback.print_exc()
        return []


if __name__ == "__main__":
    config = {
        "host": "127.0.0.1",
        "port": 5433,
        "user": "etl_user",
        "password": "etl_password",
        "dbname": "etl_db",
        "connect_timeout": 5
    }
    donnees = lire_sql("SELECT * FROM products LIMIT 5;", config)
    for ligne in donnees:
        print(ligne)


