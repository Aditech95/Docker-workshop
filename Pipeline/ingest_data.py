import click
import pandas as pd
from sqlalchemy import create_engine
from tqdm.auto import tqdm


def ingest_data(url, target_table, engine, chunksize):

    dtype = {
        "VendorID": "Int64",
        "passenger_count": "Int64",
        "trip_distance": "float64",
        "RatecodeID": "Int64",
        "store_and_fwd_flag": "string",
        "PULocationID": "Int64",
        "DOLocationID": "Int64",
        "payment_type": "Int64",
        "fare_amount": "float64",
        "extra": "float64",
        "mta_tax": "float64",
        "tip_amount": "float64",
        "tolls_amount": "float64",
        "improvement_surcharge": "float64",
        "total_amount": "float64",
        "congestion_surcharge": "float64",
    }

    parse_dates = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
    ]

    # Read first 100 rows to create the table
    df = pd.read_csv(
        url,
        nrows=100,
        dtype=dtype,
        parse_dates=parse_dates,
    )

    df.head(0).to_sql(
        name=target_table,
        con=engine,
        if_exists="replace",
        index=False,
    )

    # Read and ingest data in chunks
    df_iter = pd.read_csv(
        url,
        dtype=dtype,
        parse_dates=parse_dates,
        iterator=True,
        chunksize=chunksize,
    )

    for df_chunk in tqdm(df_iter):
        df_chunk.to_sql(
            name=target_table,
            con=engine,
            if_exists="append",
            index=False,
        )

        print(f"Inserted chunk: {len(df_chunk)}")

    print(f"Done ingesting to {target_table}")


@click.command()
@click.option("--pg-user", default="root", help="PostgreSQL user")
@click.option("--pg-pass", default="root", help="PostgreSQL password")
@click.option("--pg-host", default="localhost", help="PostgreSQL host")
@click.option("--pg-port", default=5432, type=int, help="PostgreSQL port")
@click.option("--pg-db", default="ny_taxi", help="PostgreSQL database name")
@click.option(
    "--target-table",
    default="yellow_taxi_data",
    help="Target table name"
)
@click.option("--year", default=2021, type=int, help="Dataset year")
@click.option("--month", default=1, type=int, help="Dataset month")
@click.option("--chunksize", default=100000, type=int, help="Chunk size")
def run(
    pg_user,
    pg_pass,
    pg_host,
    pg_port,
    pg_db,
    target_table,
    year,
    month,
    chunksize,
):

    engine = create_engine(
        f"postgresql+psycopg://{pg_user}:{pg_pass}@{pg_host}:{pg_port}/{pg_db}"
    )

    url_prefix = (
        "https://github.com/DataTalksClub/"
        "nyc-tlc-data/releases/download/yellow"
    )

    url = (
        f"{url_prefix}/"
        f"yellow_tripdata_{year:04d}-{month:02d}.csv.gz"
    )

    ingest_data(
        url=url,
        target_table=target_table,
        engine=engine,
        chunksize=chunksize,
    )


if __name__ == "__main__":
    run()