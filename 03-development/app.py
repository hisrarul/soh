from __future__ import annotations

import csv
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, flash, redirect, render_template, request, url_for
from werkzeug.utils import secure_filename


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
DB_PATH = BASE_DIR / "processed_files.db"
ALLOWED_EXTENSIONS = {".csv"}


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "app" / "templates"),
        static_folder=str(BASE_DIR / "app" / "static"),
    )
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret-key")
    app.config["S3_BUCKET"] = os.environ.get("CSV_S3_BUCKET", "")
    app.config["S3_PREFIX"] = os.environ.get("CSV_S3_PREFIX", "csv-uploads")
    UPLOAD_DIR.mkdir(exist_ok=True)
    init_db()

    @app.get("/")
    def index():
        return render_template("index.html", files=list_processed_files())

    @app.post("/upload")
    def upload():
        uploaded_file = request.files.get("csv_file")
        if not uploaded_file or uploaded_file.filename == "":
            flash("Choose a CSV file to upload.", "error")
            return redirect(url_for("index"))

        original_name = secure_filename(uploaded_file.filename)
        extension = Path(original_name).suffix.lower()
        if extension not in ALLOWED_EXTENSIONS:
            flash("Only .csv files are supported.", "error")
            return redirect(url_for("index"))

        stored_name = f"{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex}{extension}"
        local_path = UPLOAD_DIR / stored_name
        uploaded_file.save(local_path)

        rows = parse_csv(local_path)
        s3_key = None
        upload_status = "skipped"

        if app.config["S3_BUCKET"]:
            s3_key = f"{app.config['S3_PREFIX'].strip('/')}/{stored_name}"
            upload_to_s3(local_path, app.config["S3_BUCKET"], s3_key)
            upload_status = "uploaded"

        file_id = save_processed_file(
            original_name=original_name,
            stored_name=stored_name,
            row_count=len(rows),
            s3_bucket=app.config["S3_BUCKET"],
            s3_key=s3_key,
            upload_status=upload_status,
        )

        return redirect(url_for("details", file_id=file_id))

    @app.get("/files/<int:file_id>")
    def details(file_id: int):
        record = get_processed_file(file_id)
        if not record:
            flash("Processed file was not found.", "error")
            return redirect(url_for("index"))

        rows = parse_csv(UPLOAD_DIR / record["stored_name"])
        return render_template("details.html", file=record, rows=rows)

    return app


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS processed_files (
              id INTEGER PRIMARY KEY AUTOINCREMENT,
              original_name TEXT NOT NULL,
              stored_name TEXT NOT NULL,
              row_count INTEGER NOT NULL,
              s3_bucket TEXT,
              s3_key TEXT,
              upload_status TEXT NOT NULL,
              processed_at TEXT NOT NULL
            )
            """
        )


def parse_csv(path: Path) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        sample = handle.read(2048)
        handle.seek(0)
        has_header = csv.Sniffer().has_header(sample) if sample else False

        if has_header:
            reader = csv.DictReader(handle)
            for row in reader:
                rows.append({key or "column": value for key, value in row.items()})
            return rows

        reader = csv.reader(handle)
        for row in reader:
            rows.append({f"column_{index + 1}": value.strip() for index, value in enumerate(row)})
    return rows


def upload_to_s3(local_path: Path, bucket: str, key: str) -> None:
    try:
        boto3.client("s3").upload_file(str(local_path), bucket, key)
    except (BotoCoreError, ClientError) as error:
        raise RuntimeError(f"failed to upload {local_path.name} to s3://{bucket}/{key}") from error


def save_processed_file(
    *,
    original_name: str,
    stored_name: str,
    row_count: int,
    s3_bucket: str,
    s3_key: str | None,
    upload_status: str,
) -> int:
    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            INSERT INTO processed_files (
              original_name, stored_name, row_count, s3_bucket, s3_key,
              upload_status, processed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                original_name,
                stored_name,
                row_count,
                s3_bucket,
                s3_key,
                upload_status,
                datetime.now(timezone.utc).isoformat(timespec="seconds"),
            ),
        )
        return int(cursor.lastrowid)


def list_processed_files() -> list[sqlite3.Row]:
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        return list(
            connection.execute(
                """
                SELECT * FROM processed_files
                ORDER BY processed_at DESC, id DESC
                """
            )
        )


def get_processed_file(file_id: int) -> sqlite3.Row | None:
    with sqlite3.connect(DB_PATH) as connection:
        connection.row_factory = sqlite3.Row
        return connection.execute("SELECT * FROM processed_files WHERE id = ?", (file_id,)).fetchone()


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=True)
