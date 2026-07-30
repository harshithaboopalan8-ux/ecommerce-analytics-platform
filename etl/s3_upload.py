"""
Small supporting script — pushes processed CSVs to an S3 bucket
following a raw/processed folder convention. This is the minimal
piece needed to demonstrate cloud/ETL basics: extract from MySQL
(handled upstream in the notebook/queries) -> transform -> load to S3.

Usage:
    python s3_upload.py --bucket my-analytics-bucket

Requires AWS credentials configured via `aws configure` or env vars
(AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY).
"""

import argparse
import os
import boto3


def upload_processed_data(bucket, local_dir="../data/processed", prefix="processed"):
    s3 = boto3.client("s3")
    for fname in os.listdir(local_dir):
        if not fname.endswith(".csv"):
            continue
        local_path = os.path.join(local_dir, fname)
        s3_key = f"{prefix}/{fname}"
        s3.upload_file(local_path, bucket, s3_key)
        print(f"Uploaded {local_path} -> s3://{bucket}/{s3_key}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bucket", required=True)
    parser.add_argument("--local_dir", default="../data/processed")
    parser.add_argument("--prefix", default="processed")
    args = parser.parse_args()

    upload_processed_data(args.bucket, args.local_dir, args.prefix)


if __name__ == "__main__":
    main()
