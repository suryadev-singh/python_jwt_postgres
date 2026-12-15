
import os
import tempfile

import pyarrow.parquet as pq

from google.cloud import storage

from sqlalchemy import (
    create_engine,
    String,
    Numeric
)

from sqlalchemy.orm import (
    declarative_base,
    sessionmaker,
    Mapped,
    mapped_column
)

from sqlalchemy.dialects.postgresql import insert


# -----------------------------------
# 1. PostgreSQL connection
# -----------------------------------

DATABASE_URL = (
    "postgresql+psycopg2://postgres:password@localhost:5432/mmp_db"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


# -----------------------------------
# 2. ORM Model definition
# -----------------------------------

Base = declarative_base()


class MMPEvent(Base):

    __tablename__ = "mmp_events"

    event_id: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    mmp_provider: Mapped[str | None] = mapped_column(
        String(50)
    )

    campaign_id: Mapped[str | None] = mapped_column(
        String(100)
    )

    app_id: Mapped[str | None] = mapped_column(
        String(100)
    )

    event_name: Mapped[str | None] = mapped_column(
        String(100)
    )

    revenue: Mapped[float | None] = mapped_column(
        Numeric(15, 2)
    )


# -----------------------------------
# 3. Create table if not exists
# -----------------------------------

Base.metadata.create_all(engine)


# -----------------------------------
# 4. Read Parquet using yield
# -----------------------------------

def read_parquet_batches(file_path, batch_size):

    parquet_file = pq.ParquetFile(file_path)

    for record_batch in parquet_file.iter_batches(
        batch_size=batch_size
    ):

        yield record_batch.to_pylist()


# -----------------------------------
# 5. Ingest Parquet from GCS
# -----------------------------------

def ingest_parquet_from_gcs(
    bucket_name: str,
    blob_name: str,
    batch_size: int = 1000
):

    storage_client = storage.Client()

    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(blob_name)

    # Download Parquet file
    with tempfile.NamedTemporaryFile(
        suffix=".parquet",
        delete=False
    ) as temp_file:

        local_path = temp_file.name

    try:

        blob.download_to_filename(local_path)

        total_processed = 0

        # Create database session
        with SessionLocal.begin() as session:

            for records in read_parquet_batches(
                local_path,
                batch_size
            ):

                if not records:
                    continue

                # ORM model -> PostgreSQL upsert
                stmt = insert(MMPEvent).values(records)

                stmt = stmt.on_conflict_do_update(
                    index_elements=["event_id"],
                    set_={
                        "mmp_provider": stmt.excluded.mmp_provider,
                        "campaign_id": stmt.excluded.campaign_id,
                        "app_id": stmt.excluded.app_id,
                        "event_name": stmt.excluded.event_name,
                        "revenue": stmt.excluded.revenue
                    }
                )

                session.execute(stmt)

                total_processed += len(records)

                print(
                    f"Processed batch: {len(records)} records"
                )

        print(f"Total processed: {total_processed}")

    finally:

        if os.path.exists(local_path):
            os.remove(local_path)


# -----------------------------------
# 6. Execute ingestion
# -----------------------------------

if __name__ == "__main__":

    ingest_parquet_from_gcs(
        bucket_name="my-mmp-data-bucket",
        blob_name="mmp_data/appsflyer/mmp_events.parquet",
        batch_size=1000
    )











Loading with  csv file -
   import psycopg2

conn = psycopg2.connect(
    host="localhost",
    database="mmp_db",
    user="postgres",
    password="password"
)

cursor = conn.cursor()

with open("mmp_events.csv", "r") as file:
    cursor.copy_expert(
        """
        COPY mmp_events
        (event_id, campaign_id, app_id, event_name, revenue)
        FROM STDIN
        WITH (FORMAT CSV, HEADER TRUE)
        """,
        file
    )

conn.commit()

cursor.close()
conn.close()