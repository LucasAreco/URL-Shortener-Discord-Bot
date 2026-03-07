import uvicorn
from core.dynamo_manager import DynamoManager
from core.redis_manager import RedisManager
from core.base62_codec import Base62Codec
from core.config import settings, Config
from core.logger_config import get_logger
from creator_api.url_shortener import UrlShortener
from fastapi import Depends, FastAPI, HTTPException
from contextlib import asynccontextmanager


logger = get_logger("SHORTER")
resources = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    resources["redis"] = RedisManager(settings)    
    resources["dynamo"] =  DynamoManager(settings)
    yield
    resources.clear()

app = FastAPI(lifespan=lifespan)

def get_redis() -> RedisManager:
    r = resources.get('redis')
    if not r:
        logger.error("Dependency Error: Redis manager instance not found in resources.")
        raise HTTPException(status_code=500, detail="Redis does not init.")
    logger.info("Redis initialized successfully.")
    return r

def get_dynamo() -> DynamoManager:
    d = resources.get('dynamo')
    if not d:
        logger.error("Dependency Error: Dynamo manager instance not found in resources.")
        raise HTTPException(status_code=500, detail="Dynamo does not init.")
    logger.info("Dynamo initialized successfully.")
    return d

def get_config() -> Config:
    return settings

def get_shortener_service(
    redis: RedisManager = Depends(get_redis),
    db: DynamoManager = Depends(get_dynamo),
    config: Config = Depends(get_config)
) -> UrlShortener:
    codec = Base62Codec(config.alphabet_shuffled)
    return UrlShortener(db, redis, codec, base_url=config.base_url)


@app.post("/shorten")
async def shorten(long_url: str, expires_days: int, shortener: UrlShortener = Depends(get_shortener_service)):
    try:
        shortened_url = shortener.shorten(long_url, expires_days)
        logger.info(f"URL successfully shortened")
        return {"shorten_url": shortened_url}
    except ValueError as ve:
        logger.warning(f"Invalid parameters provided: {str(ve)}")
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as e:
        logger.error(f"Unexpected backend error during shortening: {str(e)}", exc_info=True)
        raise HTTPException(status_code=503, detail="Service unavailable (Backend error)")


if __name__ == "__main__":
    uvicorn.run(app, host=settings.listen_ip, port=settings.shorter_port)