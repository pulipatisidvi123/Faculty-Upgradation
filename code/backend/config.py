import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'prj131-faculty-upgradation-jwt-secret-key-2026')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'prj131-jwt-secure-faculty-key-token-2026')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=int(os.environ.get('JWT_ACCESS_TOKEN_EXPIRES_HOURS', 8)))
    
    # Database Configuration: Primary MySQL with SQLite fallback
    MYSQL_USER = os.environ.get('MYSQL_USER', 'faculty_user')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'faculty_pass')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = os.environ.get('MYSQL_PORT', '3306')
    MYSQL_DB = os.environ.get('MYSQL_DATABASE', 'faculty_db')
    
    DEFAULT_MYSQL_URI = f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}"
    FALLBACK_SQLITE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'faculty_upgradation.db')}"
    
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', FALLBACK_SQLITE_URI)
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 280,
        'pool_pre_ping': True,
    } if 'mysql' in SQLALCHEMY_DATABASE_URI else {}

    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max upload
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'doc', 'docx'}

    # ML Model Path
    ML_MODEL_DIR = os.path.join(BASE_DIR, 'ml')
    MODEL_FILE = os.path.join(ML_MODEL_DIR, 'model.pkl')
    SCALER_FILE = os.path.join(ML_MODEL_DIR, 'scaler.pkl')

    # CORS
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'test_faculty.db')}"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=15)


class ProductionConfig(Config):
    DEBUG = False
    # In production, require strict MYSQL_URI unless explicitly overridden
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', Config.DEFAULT_MYSQL_URI)


config_by_name = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
