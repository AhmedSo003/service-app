import os
import time
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text

db = SQLAlchemy()

def wait_for_database(app, retries=20, delay=3):
    with app.app_context():
        for attempt in range(1, retries + 1):
            try:
                db.session.execute(text("SELECT 1"))
                db.create_all()
                print("Database for DEV app is ready.")
                return
            except Exception as e:
                db.session.rollback()
                print(f"[DEV] Waiting for database ({attempt}/{retries}): {e}")
                time.sleep(delay)
        raise RuntimeError("DEV database is not reachable after several retries.")

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "default-dev-secret")
    app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    from . import models
    from .routes import main
    from .auth import get_current_user, has_group

    @app.context_processor
    def inject_user_context():
        user = get_current_user()
        return {
            "current_user": user,
            "can_view": has_group(user, "admins", "dev-users", "dev-editors"),
            "can_add": has_group(user, "admins", "dev-editors"),
            "can_delete": has_group(user, "admins"),
        }

    app.register_blueprint(main)
    wait_for_database(app)
    return app
