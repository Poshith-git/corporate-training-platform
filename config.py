import os
from dotenv import load_dotenv

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """
    Base configuration.
    Local development uses SQLite/MySQL via env vars.
    In AWS deployment, set DATABASE_URL to point to Amazon RDS (MySQL)
    and set USE_S3=true (S3 wiring left as TODO hooks in utils/storage.py).
    """

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

    # Database
    # Local dev default: SQLite.
    # Example: sqlite:///training_platform.db
    SQLALCHEMY_DATABASE_URI = os.environ.get(
    "DATABASE_URL",
    "sqlite:///training_platform.db"
)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # File uploads (Phase 2: swap for Amazon S3 bucket)
    UPLOAD_FOLDER = os.path.join(basedir, "static", "uploads")
    CERTIFICATE_FOLDER = os.path.join(basedir, "static", "certificates")
    MAX_CONTENT_LENGTH = 200 * 1024 * 1024  # 200 MB max upload (videos)

    ALLOWED_PDF_EXTENSIONS = {"pdf"}
    ALLOWED_PPT_EXTENSIONS = {"ppt", "pptx"}
    ALLOWED_VIDEO_EXTENSIONS = {"mp4", "mov", "avi", "mkv"}

    # Feature flag for future S3 integration
    USE_S3 = os.environ.get("USE_S3", "false").lower() == "true"
    S3_BUCKET = os.environ.get("S3_BUCKET", "")
    AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

    # Gamification
    XP_PER_MODULE_COMPLETE = 10
    XP_PER_QUIZ_PASS = 50

    # Badge thresholds (based on number of completed courses)
    BADGE_THRESHOLDS = {
        "Beginner": 1,
        "Learner": 3,
        "Expert": 5,
    }
