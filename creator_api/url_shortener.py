import core.base62_codec as base62_codec
from core.dynamo_manager import DynamoManager
import core.redis_manager as redis_manager
import datetime as dt
import re

URL_PATTERN = re.compile(r"^(http(s)?:\/\/(.)?)[-a-zA-Z0-9@:%._\+~#=]{2,256}\.[a-z]{2,6}\b([-a-zA-Z0-9()@:%_\+.~#?&//=]*)$")

class UrlShortener:
    def __init__(self, database: DynamoManager, 
                redis: redis_manager.RedisManager, 
                encoder: base62_codec.Base62Codec, base_url: str):
        self.database = database
        self.redis = redis
        self.__encoder = encoder
        self.__base_url = base_url

    def _generate_url_data(self, short_id: str, url: str, expire_days: int) -> dict:
        creation_datetime = dt.datetime.now()
        expires_datetime = creation_datetime + dt.timedelta(days=expire_days)
        return {
            'short_id': short_id,
            'long_url': url,
            'clicks': 0,
            'created_at': creation_datetime.isoformat(),
            'expires_at': int(expires_datetime.timestamp()),
        }

    def shorten(self, url: str, expire_days: int) -> str:
        if not (1 <= expire_days <= 30):
            raise ValueError("Expiration must be between 1 and 30 days.")
        
        if not URL_PATTERN.match(url):
            raise ValueError("Url is invalid.")

        next_id = self.redis.get_next_id("global-counter") 
        short_code = self.__encoder.encode(next_id)
        url_data = self._generate_url_data(short_code, url, expire_days)

        try:
            self.redis.add_url(short_code, url_data)
        except:
            pass

        self.database.save_url(url_data)

        return self.__base_url + short_code



