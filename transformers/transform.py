import pandas as pd
import logging
from datetime import datetime
from decimal import Decimal

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)


def transformer_donnees(donnees, source):
    """
    Nettoie et transforme une liste de dictionnaires.
    Retourne un DataFrame pandas propre.
    """
    log.info(f"Transformation de {len(donnees)} enregistrements depuis '{source}'...")

    df = pd.DataFrame(donnees)

    # 1. Supprimer les doublons
    avant = len(df)
    df = df.drop_duplicates()
    log.info(f"Doublons supprimes : {avant - len(df)}")

    # 2. Supprimer les lignes vides
    df = df.dropna(how="all")

    # 3. Convertir les Decimal en float (probleme PostgreSQL)
    for col in df.columns:
        if df[col].dtype == object:
            df[col] = df[col].apply(
                lambda x: float(x) if isinstance(x, Decimal) else x
            )

    # 4. Ajouter colonnes de metadata
    df["source"]        = source
    df["transforme_le"] = datetime.now().isoformat()

    log.info(f"Transformation terminee : {len(df)} lignes propres.")
    return df


if __name__ == "__main__":
    # Test avec les donnees SQL
    import sys
    sys.path.append(".")
    from extractors.sql_extractor import lire_sql

    config = {
        "host": "127.0.0.1",
        "port": 5433,
        "user": "etl_user",
        "password": "etl_password",
        "dbname": "etl_db",
        "connect_timeout": 5
    }

    donnees = lire_sql("SELECT * FROM products;", config)
    df = transformer_donnees(donnees, "sql")
    print(df)
    print()
    print(df.dtypes)


