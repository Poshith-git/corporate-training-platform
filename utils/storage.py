"""
File storage helper.

Phase 1 (local): saves files under static/uploads/<category>/.
Phase 2 (AWS): set USE_S3=true and S3_BUCKET in the environment. Because
paths are handled through this single module, swapping storage backends
does not require touching route code.
"""

import os
import uuid
from flask import current_app
from werkzeug.utils import secure_filename


def _allowed(filename, allowed_extensions):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def save_upload(file_storage, category, allowed_extensions):
    """
    Save an uploaded file (PDF / PPT / Video) to local disk (Phase 1)
    or S3 (Phase 2). Returns the path/URL to store in DB.
    """
    if file_storage is None or file_storage.filename == "":
        return None

    filename = secure_filename(file_storage.filename)
    if not _allowed(filename, allowed_extensions):
        raise ValueError(f"File type not allowed: {filename}")

    unique_name = f"{uuid.uuid4().hex}_{filename}"

    if current_app.config.get("USE_S3"):
        return _save_to_s3(file_storage, category, unique_name)

    return _save_locally(file_storage, category, unique_name)


def _save_locally(file_storage, category, unique_name):
    category_folder = os.path.join(current_app.config["UPLOAD_FOLDER"], category)
    os.makedirs(category_folder, exist_ok=True)
    full_path = os.path.join(category_folder, unique_name)
    file_storage.save(full_path)

    # Store path relative to static/ so templates can use url_for('static', filename=...)
    return os.path.join("uploads", category, unique_name).replace("\\", "/")


def _save_to_s3(file_storage, category, unique_name):
    import boto3
    from botocore.exceptions import ClientError

    bucket = current_app.config.get("S3_BUCKET")

    if not bucket:
        raise RuntimeError("S3_BUCKET is not configured.")
    region = current_app.config.get("AWS_REGION", "us-east-1")
    key = f"{category}/{unique_name}"

    s3 = boto3.client("s3", region_name=region)

    try:
        s3.upload_fileobj(
            file_storage,
            bucket,
            key,
            ExtraArgs={"ContentType": file_storage.content_type or "application/octet-stream"},
        )
    except ClientError as e:
        raise RuntimeError(f"S3 upload failed: {e}")

    # Return the full S3 URL. This is stored in the DB and used directly
    # in templates instead of url_for('static', ...).
    return f"https://{bucket}.s3.{region}.amazonaws.com/{key}"


def is_s3_url(path):
    """Helper for templates/routes to distinguish an S3 URL from a local relative path."""
    return bool(path) and path.startswith("https://")