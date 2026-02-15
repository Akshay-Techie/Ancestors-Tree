"""Application configuration for AnceTree."""
import os
from urllib.parse import quote_plus


class Config:
    """Base configuration."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ancetree-dev-secret'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True, 'pool_recycle': 300}


class DevelopmentConfig(Config):
    """Development configuration."""
    MYSQL_USER = os.environ.get('MYSQL_USER', 'ancetree')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', 'ancetree_pass')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = os.environ.get('MYSQL_PORT', '3306')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'ancetree_db')
    _pw = quote_plus(MYSQL_PASSWORD) if MYSQL_PASSWORD else ''
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{_pw}@"
        f"{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )


class ProductionConfig(Config):
    """Production configuration (env-based)."""
    MYSQL_USER = os.environ.get('MYSQL_USER')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD')
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'mysql')
    MYSQL_PORT = os.environ.get('MYSQL_PORT', '3306')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'ancetree_db')
    _pw = quote_plus(MYSQL_PASSWORD) if MYSQL_PASSWORD else ''
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{MYSQL_USER}:{_pw}@"
        f"{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}"
    )


config_by_name = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig,
}
