import uvicorn
from fastapi import Depends, FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
from core.dynamo_manager import DynamoManager
from core.redis_manager import RedisManager
from core.config import Config, settings
from redirect_server.redirect_service import RedirectService
from core.logger_config import get_logger

logger = get_logger("REDIRECT_SERVER")
resources = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    redis_manager = RedisManager(settings)
    db_manager = DynamoManager(settings)
    resources["redis"] = redis_manager
    resources["dynamo"] = db_manager

    yield
    resources.clear()

app = FastAPI(lifespan=lifespan)

def get_config() -> Config:
    return settings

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

def get_redirect_service(redis: RedisManager = Depends(get_redis), db: DynamoManager = Depends(get_dynamo)) -> RedirectService:
    return RedirectService(redis, db)

@app.get("/stats/{short_id}")
async def get_stats(short_id: str, redirector: RedirectService = Depends(get_redirect_service)):
    stats = redirector.create_stats(short_id)
    if stats:
        logger.info(f"Server gets stats successfully.")

    return stats

    
@app.get("/{short_id}")
async def redirect_url(short_id: str, background_tasks: BackgroundTasks, redirector: RedirectService = Depends(get_redirect_service)):
    long_url = redirector.resolve_url(short_id, background_tasks.add_task)

    if not long_url:
        logger.warning(f"Redirector not found long_url for {short_id}")
        raise HTTPException(status_code=404)

    logger.info(f"Redirector redirects long_url successfully.")

    return RedirectResponse(long_url)

    

if __name__ == "__main__": 
    uvicorn.run(app, host=settings.listen_ip, port=settings.redirect_port)