from google.cloud import storage

def upload_parquet_to_gcs(
    local_file_path: str,
    bucket_name: str,
    destination_blob_name: str
):
    # Initialize GCS client
    client = storage.Client()

    # Get bucket
    bucket = client.bucket(bucket_name)

    # Create blob
    blob = bucket.blob(destination_blob_name)

    # Upload Parquet file
    blob.upload_from_filename(
        local_file_path,
        content_type="application/octet-stream"
    )

    print(
        f"Uploaded successfully: "
        f"gs://{bucket_name}/{destination_blob_name}"
    )


if __name__ == "__main__":

    upload_parquet_to_gcs(
        local_file_path="data/mmp_events.parquet",
        bucket_name="my-mmp-data-bucket",
        destination_blob_name="mmp_data/appsflyer/mmp_events.parquet"
    )