from fastapi import HTTPException
from core.dynamo_manager import DynamoManager
from core.redis_manager import RedisManager


class RedirectService:
    def __init__(self, redis: RedisManager, db: DynamoManager):
        self.__redis = redis
        self.__db = db

    def resolve_url(self, short_id: str, add_task_func):
        long_url = None
        try:
            long_url = self.__redis.get_long_url(short_id)
            if long_url:
                current_clicks = self.__redis.increment_clicks(short_id)
                if current_clicks and current_clicks % 10 == 0:
                    add_task_func(self.__db.update_clicks, short_id, 10)
                return long_url
        except: 
            pass 

        url_data = self.__db.get_url_data(short_id)

        if url_data:
            long_url = url_data['long_url']
            try:
                self.__redis.add_url(short_id, url_data)
                self.__redis.increment_clicks(short_id) 
            except:
                pass                
            return long_url    
        
        raise HTTPException(status_code=404, detail="Short URL not found")

    def create_stats(self, short_id: str) -> dict:
        try:
            stats = self.__redis.get_stats(short_id)
            if stats:
                return stats
        except Exception as e:
            pass

        try:
            stats = self.__db.get_url_data(short_id)
            if stats:
                try:
                    self.__redis.add_url(short_id, stats)
                except Exception as e:
                    print(f"Error llenando caché: {e}")
                return stats
        except:
            raise HTTPException(status_code=503, detail="Service unavailable (Database error)")
        


        raise HTTPException(status_code=404, detail="Stats not found")



