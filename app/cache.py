from typing import Annotated
import redis
from fastapi import Depends
from app.config import settings

REDIS_URL = settings.REDIS_URL

redis_pool = redis.ConnectionPool.from_url(
    REDIS_URL,
    decode_responses=True,
)


def get_redis() -> redis.Redis:
    return redis.Redis(connection_pool=redis_pool)


RedisDep = Annotated[redis.Redis, Depends(get_redis)]