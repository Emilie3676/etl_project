from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import requests
from bs4 import BeautifulSoup
import pandas as pd
import boto3
import io
from botocore.client import Config

default_args = {
    'owner': 'etl',
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

MINIO_ENDPOINT = "http://etl_minio:9000"
MINIO_ACCESS   = "minioadmin"
MINIO_SECRET   = "minioadmin"


def get_s3():
    return boto3.client(
        "s3",
        endpoint_url=MINIO_ENDPOINT,
        aws_access_key_id=MINIO_ACCESS,
        aws_secret_access_key=MINIO_SECRET,
        config=Config(signature_version="s3v4"),
        region_name="us-east-1"
    )


def save_to_minio(df, bucket, key):
    s3 = get_s3()
    try:
        s3.head_bucket(Bucket=bucket)
    except Exception:
        s3.create_bucket(Bucket=bucket)
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    s3.put_object(Bucket=bucket, Key=key, Body=buf, ContentType="text/csv")
    print(f"Sauvegarde : {bucket}/{key}")


def tache_scraping():
    livres = []
    url = "https://books.toscrape.com/catalogue/page-1.html"
    for page in range(1, 3):
        r = requests.get(url, timeout=10)
        soup = BeautifulSoup(r.text, "lxml")
        for article in soup.find_all("article", class_="product_pod"):
            livres.append({
                "titre": article.find("h3").find("a")["title"],
                "prix":  article.find("p", class_="price_color").text.strip(),
                "note":  article.find("p", class_="star-rating")["class"][1],
            })
        suivant = soup.find("li", class_="next")
        if suivant:
            url = "https://books.toscrape.com/catalogue/" + suivant.find("a")["href"]
        else:
            break
    df = pd.DataFrame(livres)
    save_to_minio(df, "raw", "livres_web/livres.csv")
    print(f"{len(livres)} livres scrapes")


def tache_api():
    r = requests.get(
        "https://openlibrary.org/search.json",
        params={"q": "python", "limit": 20},
        timeout=10
    )
    docs = r.json().get("docs", [])
    livres = [{"titre": d.get("title"), "auteur": d.get("author_name", [""])[0]} for d in docs]
    df = pd.DataFrame(livres)
    save_to_minio(df, "raw", "livres_api/livres.csv")
    print(f"{len(livres)} livres API")


def tache_csv():
    df = pd.read_csv("/opt/airflow/dags/Books.csv", encoding="latin-1", on_bad_lines="skip", nrows=1000)
    df = df[["ISBN", "Book-Title", "Book-Author", "Year-Of-Publication", "Publisher"]]
    save_to_minio(df, "raw", "livres_csv/livres.csv")
    print(f"{len(df)} livres CSV")


with DAG(
    dag_id="pipeline_etl",
    default_args=default_args,
    description="Pipeline ETL complet",
    schedule_interval="@daily",
    start_date=datetime(2026, 1, 1),
    catchup=False,
) as dag:

    t1 = PythonOperator(task_id="extraction_web", python_callable=tache_scraping)
    t2 = PythonOperator(task_id="extraction_api", python_callable=tache_api)
    t3 = PythonOperator(task_id="extraction_csv", python_callable=tache_csv)

    t1 >> t2 >> t3


