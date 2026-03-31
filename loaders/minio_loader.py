from minio import Minio
import pandas as pd
import logging
import io

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)


def creer_client_minio():
    client = Minio(
        "localhost:9000",
        access_key="minioadmin",
        secret_key="minioadmin",
        secure=False
    )
    return client


def creer_bucket_si_absent(client, bucket):
    try:
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)
            log.info(f"Bucket cree : {bucket}")
        else:
            log.info(f"Bucket existant : {bucket}")
    except Exception as e:
        raise e


def charger_dans_minio(donnees, bucket, nom_fichier):
    log.info(f"Chargement de {len(donnees)} enregistrements dans {bucket}/{nom_fichier}...")
    try:
        client = creer_client_minio()
        creer_bucket_si_absent(client, bucket)
        df = pd.DataFrame(donnees)
        csv_buffer = io.BytesIO()
        df.to_csv(csv_buffer, index=False, encoding="utf-8")
        csv_buffer.seek(0)
        taille = csv_buffer.getbuffer().nbytes
        client.put_object(
            bucket_name=bucket,
            object_name=nom_fichier,
            data=csv_buffer,
            length=taille,
            content_type="text/csv"
        )
        log.info(f"Fichier charge avec succes : {bucket}/{nom_fichier}")
        return True
    except Exception as e:
        log.error(f"Erreur MinIO : {e}")
        return False


