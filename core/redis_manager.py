import redis
from core.config import Config

TTL = 86400

class RedisManager:
    def __init__(self, config: Config):
        self.__redis_client = redis.Redis(
            host=config.redis_host, 
            port=config.redis_port, 
            db=0, 
            decode_responses=True
        )
        try:
            self.__redis_client.setnx('global-counter', 1000000)
        except redis.RedisError:
            return None

    def add_url(self, short_id: str, url_data: dict, ttl: int = TTL) -> str:
        self.__redis_client.hset(short_id, mapping=url_data)
        self.__redis_client.expire(short_id, ttl)

    
    def get_long_url(self, short_id: str) -> str:
        long_url = self.__redis_client.hget(short_id, 'long_url') 
        if long_url:
            self.__redis_client.expire(short_id, TTL)
            return long_url

    
    def get_stats(self, short_id: str) -> dict: 
        long_url = self.get_long_url(short_id)
        if long_url:
            clicks = self.__redis_client.hget(short_id, 'clicks')
            expires_at = self.__redis_client.hget(short_id, 'expires_at')
            return {"long_url": long_url, "clicks": int(clicks), "expires_at": float(expires_at)}
        

    def increment_clicks(self, short_id: str) -> int:
        return self.__redis_client.hincrby(short_id, 'clicks', 1)

    def get_next_id(self, key: str) -> int:
        return self.__redis_client.incr(key)
