from flask import Flask
from extensions import db, migrate, ma, jwt
from errors import register_error_handlers
from config import Config
from routers import api_bp
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Детальна інформація про конфігурацію
    print("=" * 50)
    print("APP CONFIGURATION")
    print("=" * 50)
    print(f"JWT Secret Key: {app.config.get('JWT_SECRET_KEY')}")
    print(f"JWT Secret Key length: {len(app.config.get('JWT_SECRET_KEY', ''))}")
    print(f"JWT Secret Key is set: {bool(app.config.get('JWT_SECRET_KEY'))}")
    print("=" * 50)
    
    # init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)
    jwt.init_app(app)

    # error handlers
    register_error_handlers(app)

    # routers
    app.register_blueprint(api_bp, url_prefix="/api")

    return app

if __name__ == "__main__":
    app = create_app()
    
    # Створення таблиць, якщо їх немає
    with app.app_context():
        try:
            db.create_all()
            print("Database tables created/verified")
        except Exception as e:
            print(f"Database error: {e}")
    
    print("Starting Flask server on http://127.0.0.1:5000")
    app.run(debug=True)