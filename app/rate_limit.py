import redis
from fastapi import HTTPException, status, Depends, Request
from typing import Annotated
from app.models import User
from app.cache import RedisDep
from security import get_current_user

RATE_LIMIT = 10     
WINDOW_SECONDS = 60  
LOGIN_RATE_LIMIT = 5

def rate_limit_shorten(current_user: Annotated[User,Depends(get_current_user)], cache: RedisDep):
    key = f"rate_limit:shorten:{current_user.id}"

    try:
        count = cache.incr(key)
        if count == 1:
            cache.expire(key, WINDOW_SECONDS)

        if count > RATE_LIMIT:
            ttl = cache.ttl(key)
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Try again later.",
                headers={"Retry-After": str(max(ttl, 1))},
            )
    except redis.RedisError:
        pass

def rate_limit_login(request: Request,cache: RedisDep):
    client_ip = request.client.host if request.client else "unknown"
    key = f"rate_limit:login:{client_ip}"

    try:
        count = cache.incr(key)

        if count == 1:
            cache.expire(key, WINDOW_SECONDS)

        if count > LOGIN_RATE_LIMIT:
            ttl = cache.ttl(key)

            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Try again later.",
                headers={"Retry-After": str(max(ttl,1))},
            )
    except redis.RedisError:
        pass
