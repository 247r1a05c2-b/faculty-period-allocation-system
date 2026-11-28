# Faculty Allocation & Timetable System
import hmac
import os

from flask import Flask, abort, redirect, url_for, request
from config import Config

app = Flask(__name__)
app.config.from_object(Config)
app.config["DEBUG"] = False
os.makedirs(app.config.get("EXPORT_FOLDER", "exports"), exist_ok=True)

from modules.db import mysql
mysql.init_app(app)

from modules.auth import auth
from modules.admin_routes import admin
from modules.faculty_routes import faculty_bp
app.register_blueprint(auth)
app.register_blueprint(admin)
app.register_blueprint(faculty_bp)


@app.route("/")
def index():
    return redirect(url_for("auth.login"))


@app.route("/health")
def health():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT 1 AS ok")
        cur.fetchone()
        cur.close()
        return {"status": "ok", "database": "connected"}, 200
    except Exception:
        return {"status": "error", "database": "unavailable"}, 503


@app.route("/setup", methods=["POST"])
def setup():
    """One-time admin bootstrap; disabled unless deployment secrets are configured."""
    setup_token = os.environ.get("SETUP_TOKEN", "")
    admin_username = os.environ.get("INITIAL_ADMIN_USERNAME", "").strip()
    admin_password = os.environ.get("INITIAL_ADMIN_PASSWORD", "")

    if not setup_token or not admin_username or len(admin_password) < 14:
        abort(404)

    supplied_token = request.form.get("token", "")
    if not hmac.compare_digest(supplied_token, setup_token):
        abort(404)

    from werkzeug.security import generate_password_hash

    cur = mysql.connection.cursor()
    try:
        cur.execute("SELECT COUNT(*) AS cnt FROM users")
        count = cur.fetchone()["cnt"]
        if count:
            mysql.connection.rollback()
            return {"status": "already_initialized"}, 409

        cur.execute(
            "INSERT INTO users (username, password_hash, role) "
            "VALUES (%s, %s, 'admin')",
            (admin_username, generate_password_hash(admin_password)),
        )
        mysql.connection.commit()
        return {"status": "admin_created", "next": "/login"}, 201
    except Exception:
        mysql.connection.rollback()
        return {"status": "setup_failed"}, 500
    finally:
        cur.close()


if __name__ == "__main__":
    app.run(
        debug=False,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5001)),
    )
