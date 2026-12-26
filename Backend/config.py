import os


def _env_str(key, default):
    val = os.environ.get(key)
    if not val or 'os.environ.get' in val:
        return default
    return val


def _env_int(key, default):
    val = _env_str(key, str(default))
    try:
        return int(val)
    except ValueError:
        return default


def _get_database_uri():
    uri = _env_str(
        'DATABASE_URL',
        'postgresql://postgres:%23pHVZa5Y.j%2F8C%23W@db.uhdqqbvhcmcsspxfwsfc.supabase.co:5432/postgres',
    )
    if uri.startswith('postgres://'):
        uri = uri.replace('postgres://', 'postgresql+psycopg://', 1)
    elif uri.startswith('postgresql://'):
        uri = uri.replace('postgresql://', 'postgresql+psycopg://', 1)
    return uri


def _ensure_redis_ssl(url):
    if url.startswith('rediss://') and 'ssl_cert_reqs=' not in url:
        sep = '&' if '?' in url else '?'
        return f"{url}{sep}ssl_cert_reqs=CERT_NONE"
    return url


_DEFAULT_REDIS_URL = 'rediss://default:gQAAAAAABAS3AAIgcDIxNDhhNWJkMWRmYmE0ZGU2OWI1MjdiNzVmYTBiYzU0YQ@quiet-eagle-263351.upstash.io:6379'


class Config:

    SECRET_KEY = _env_str('SECRET_KEY', 'my_secret_key')
    SQLALCHEMY_DATABASE_URI = _get_database_uri()

    SECURITY_PASSWORD_SALT = _env_str('SECURITY_PASSWORD_SALT', 'my_serect_key')
    SECURITY_PASSWORD_HASH = 'bcrypt'
    SECURITY_REGISTERABLE = False
    WTF_CSRF_ENABLED = False
    SECURITY_TOKEN_AUTHENTICATION_HEADER = 'Authentication-Token'

    CELERY_BROKER_URL     = _ensure_redis_ssl(_env_str('CELERY_BROKER_URL', _DEFAULT_REDIS_URL))
    CELERY_RESULT_BACKEND = _ensure_redis_ssl(_env_str('CELERY_RESULT_BACKEND', _DEFAULT_REDIS_URL))

    MAIL_SERVER   = _env_str('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT     = _env_int('MAIL_PORT', 587)
    MAIL_USE_TLS  = _env_str('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = _env_str('MAIL_USERNAME', 'tithiii1903@gmail.com')
    MAIL_PASSWORD = _env_str('MAIL_PASSWORD', 'wfkylrzlzquydjqh')
    MAIL_DEFAULT_SENDER = _env_str('MAIL_DEFAULT_SENDER', 'tithiii1903@gmail.com')

    CACHE_TYPE            = 'RedisCache'
    CACHE_REDIS_URL       = _ensure_redis_ssl(_env_str('CACHE_REDIS_URL', _DEFAULT_REDIS_URL))
    CACHE_DEFAULT_TIMEOUT = 300
