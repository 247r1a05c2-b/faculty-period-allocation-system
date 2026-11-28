import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")
    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY is required. Generate a long random value and configure it "
            "in your deployment environment or local .env file."
        )

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = bool(
        os.environ.get("VERCEL")
        or os.environ.get("RENDER")
        or os.environ.get("FLASK_ENV") == "production"
    )

    if os.environ.get("EXPORT_FOLDER"):
        EXPORT_FOLDER = os.environ["EXPORT_FOLDER"]
    elif os.environ.get("VERCEL"):
        EXPORT_FOLDER = "/tmp/faculty-allocation-exports"
    else:
        EXPORT_FOLDER = os.path.join(os.path.dirname(__file__), "exports")
