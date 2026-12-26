import os


def _get_database_uri():
    uri = os.environ.get('DATABASE_URL', 'sqlite:///hospital.db')
    if uri.startswith('postgres://'):
        uri = uri.replace('postgres://', 'postgresql://', 1)
    return uri


class Config:

    SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key')
    SQLALCHEMY_DATABASE_URI = _get_database_uri()

    SECURITY_PASSWORD_SALT = os.environ.get('SECURITY_PASSWORD_SALT', 'your_password_salt')
    SECURITY_PASSWORD_HASH = 'bcrypt'
    SECURITY_REGISTERABLE = False
    WTF_CSRF_ENABLED = False
    SECURITY_TOKEN_AUTHENTICATION_HEADER = 'Authentication-Token'

    CELERY_BROKER_URL     = os.environ.get('CELERY_BROKER_URL', 'redis://127.0.0.1:6379/0')
    CELERY_RESULT_BACKEND = os.environ.get('CELERY_RESULT_BACKEND', 'redis://127.0.0.1:6379/0')

    MAIL_SERVER   = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT     = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS  = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', '24f2000636@ds.study.iitm.ac.in')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'ezgqlfxghlldjbxv')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', '24f2000636@ds.study.iitm.ac.in')

    CACHE_TYPE            = 'RedisCache'
    CACHE_REDIS_URL       = os.environ.get('CACHE_REDIS_URL', 'redis://127.0.0.1:6379/1')
    CACHE_DEFAULT_TIMEOUT = 300
