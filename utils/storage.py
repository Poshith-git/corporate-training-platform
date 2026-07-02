"""
File storage helper.

Phase 1 (local): saves files under static/uploads/<category>/.
Phase 2 (AWS): set USE_S3=true and S3_BUCKET in .env, then implement the
boto3 upload calls in the marked TODO section below. Because paths are
handled through this single module, swapping storage backends does not
require touching route code.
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
    or S3 (Phase 2 - TODO). Returns the relative path to store in DB.
    """
    if file_storage is None or file_storage.filename == "":
        return None

    filename = secure_filename(file_storage.filename)
    if not _allowed(filename, allowed_extensions):
        raise ValueError(f"File type not allowed: {filename}")

    unique_name = f"{uuid.uuid4().hex}_{filename}"

    if current_app.config.get("USE_S3"):
        # TODO (Phase 2 - AWS S3):
        #   import boto3
        #   s3 = boto3.client("s3")
        #   s3.upload_fileobj(file_storage, current_app.config["S3_BUCKET"],
        #                      f"{category}/{unique_name}")
        #   return f"https://{current_app.config['S3_BUCKET']}.s3.amazonaws.com/{category}/{unique_name}"
        raise NotImplementedError("S3 upload not yet implemented. Set USE_S3=false for local dev.")

    category_folder = os.path.join(current_app.config["UPLOAD_FOLDER"], category)
    os.makedirs(category_folder, exist_ok=True)
    full_path = os.path.join(category_folder, unique_name)
    file_storage.save(full_path)

    # Store path relative to static/ so templates can use url_for('static', filename=...)
    return os.path.join("uploads", category, unique_name).replace("\\", "/")
