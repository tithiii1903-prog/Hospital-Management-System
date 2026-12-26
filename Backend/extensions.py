from flask_caching import Cache
from flask_mail import Mail
import logging

class SafeCache(Cache):
    def get(self, *args, **kwargs):
        try:
            return super().get(*args, **kwargs)
        except Exception as e:
            logging.error(f"[CACHE ERROR] get() failed: {e}")
            return None

    def set(self, *args, **kwargs):
        try:
            return super().set(*args, **kwargs)
        except Exception as e:
            logging.error(f"[CACHE ERROR] set() failed: {e}")
            pass

    def delete(self, *args, **kwargs):
        try:
            return super().delete(*args, **kwargs)
        except Exception as e:
            logging.error(f"[CACHE ERROR] delete() failed: {e}")
            pass

    def clear(self):
        try:
            return super().clear()
        except Exception as e:
            logging.error(f"[CACHE ERROR] clear() failed: {e}")
            pass

cache = SafeCache()
mail = Mail()
