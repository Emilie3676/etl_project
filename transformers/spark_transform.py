from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, upper, regexp_replace, current_timestamp
from pyspark.sql.types import FloatType

def creer_session_spark():
    spark = SparkSession.builder \
        .appName("ETL_Transform") \
        .master("local") \
        .getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")
    return spark

def transformer_livres(spark, donnees):
    print(f"Transformation de {len(donnees)} livres...")
    df = spark.createDataFrame(donnees)
    df = df.withColumn("prix", regexp_replace(col("prix"), "[^0-9.]", ""))
    df = df.withColumn("prix", col("prix").cast(FloatType()))
    df = df.withColumn("note", upper(trim(col("note"))))
    df = df.withColumn("transforme_le", current_timestamp())
    df = df.dropDuplicates(["titre"])
    print(f"Lignes apres transformation : {df.count()}")
    df.show(5, truncate=False)
    return df

if __name__ == "__main__":
    donnees = [
        {"titre": "Book One",   "prix": "51.77", "note": "Three", "disponibilite": "In stock"},
        {"titre": "Book Two",   "prix": "22.99", "note": "Five",  "disponibilite": "In stock"},
        {"titre": "Book One",   "prix": "51.77", "note": "Three", "disponibilite": "In stock"},
    ]
    spark = creer_session_spark()
    df = transformer_livres(spark, donnees)
    spark.stop()


