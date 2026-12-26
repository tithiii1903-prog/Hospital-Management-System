class Config:
    
    SECRET_KEY = 'your-secret-key'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///hospital.db'
    
    SECURITY_PASSWORD_SALT = 'your_password_salt'
    SECURITY_PASSWORD_HASH = 'bcrypt'
    SECURITY_REGISTERABLE = False
    WTF_CSRF_ENABLED = False
    SECURITY_TOKEN_AUTHENTICATION_HEADER = 'Authentication-Token'
    

    CELERY_BROKER_URL     = 'redis://127.0.0.1:6379/0'
    CELERY_RESULT_BACKEND = 'redis://127.0.0.1:6379/0'


    MAIL_SERVER   = 'smtp.gmail.com'
    MAIL_PORT     = 587
    MAIL_USE_TLS  = True
    MAIL_USERNAME = '24f2000636@ds.study.iitm.ac.in'       
    MAIL_PASSWORD = 'ezgqlfxghlldjbxv'           
    MAIL_DEFAULT_SENDER = '24f2000636@ds.study.iitm.ac.in'  

    CACHE_TYPE            = 'RedisCache'
    CACHE_REDIS_URL       = 'redis://127.0.0.1:6379/1'
    CACHE_DEFAULT_TIMEOUT = 300   
