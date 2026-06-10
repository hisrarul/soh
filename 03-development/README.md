# 03-development - CSV Processing Web App

This is a small Python web application that accepts CSV uploads, prints the
processed rows in the browser, keeps a local history of processed files, and
uploads each processed CSV to S3 when S3 configuration is provided.

## Features

- Upload `.csv` files from a browser.
- Parse rows with or without headers.
- Show processed file history.
- Show processed CSV rows in the browser.
- Upload processed CSV files to S3.
- Provision S3 lifecycle transition to Glacier Instant Retrieval using Terraform.

## Run Locally

```bash
cd 03-development
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open:

```text
http://localhost:5001
```

## Enable S3 Upload

Set these before starting the app:

```bash
export CSV_S3_BUCKET=soh-g42-assignment-june-2026-development
export CSV_S3_PREFIX=csv-uploads
export AWS_REGION=us-east-1
PORT=5001 python app.py
```

The application uploads files to:

```text
s3://<soh-g42-assignment-june-2026-development>/csv-uploads/<generated-file-name>.csv
```

## S3 Bucket and Glacier Lifecycle

Terraform creates:

- private S3 bucket
- public access block
- default AES256 encryption
- versioning
- lifecycle rule for `csv-uploads/` objects
- transition to `GLACIER_IR`

```bash
cd 03-development/terraform
cp terraform.tfvars.example terraform.tfvars
# edit bucket_name
terraform init
terraform plan
terraform apply
```

After apply, use the output bucket name as `CSV_S3_BUCKET`.

## Notes

- Uploaded files are also kept locally under `uploads/` so processed history can
  be viewed during a local demo.
- Local history is stored in SQLite at `processed_files.db`.
- `GLACIER_IR` is used so archived objects remain quickly retrievable while
  still satisfying the Glacier lifecycle requirement.

