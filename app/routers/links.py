import redis
from app.cache import RedisDep
from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.responses import RedirectResponse
from app.database import SessionDep
from typing import Annotated
from sqlmodel import select
from security import get_current_user
from app.models import Link, User, LinkCreate
from app.services.encoder import encode_base62
from app.rate_limit import rate_limit_shorten

router = APIRouter(tags=["Links"])


@router.get("/links/me", response_model=list[Link])
def get_my_links(session: SessionDep, current_user: Annotated[User, Depends(get_current_user)]):
   statement = select(Link).where(Link.user_id == current_user.id)
   links = session.exec(statement).all()
   return links

@router.delete("/links/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(
    id: int,
    session: SessionDep,
    cache: RedisDep,
    current_user: Annotated[User, Depends(get_current_user)],
):
    link = session.get(Link, id)

    if not link:
        raise HTTPException(status_code=404, detail="link not found")

    if link.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to delete this link")

    short_code = link.short_code

    session.delete(link)
    session.commit()

    try:
        cache.delete(f"link:{short_code}")
    except redis.RedisError:
        pass

    return
   

@router.post("/shorten", dependencies=[Depends(rate_limit_shorten)])
def create_shortcode(link_in: LinkCreate, session : SessionDep, current_user: Annotated[User,Depends(get_current_user)]):
  new_link = Link(original_url=str(link_in.original_url), user_id=current_user.id)
  session.add(new_link)
  session.commit()
  session.refresh(new_link)

  new_link.short_code = encode_base62(new_link.id)
  session.add(new_link)
  session.commit()
  session.refresh(new_link)
  return new_link


@router.get("/{short_code}")
def redirect_url(short_code: str, session: SessionDep, cache: RedisDep):
    cache_key = f"link:{short_code}"
    cached_url = None
    try:
        cached_url = cache.get(cache_key)
    except redis.RedisError:
        pass

    if cached_url:
        return RedirectResponse(
            url=cached_url,
            status_code=status.HTTP_307_TEMPORARY_REDIRECT,
        )

    statement = select(Link).where(Link.short_code == short_code)
    link = session.exec(statement).first()

    if not link:
        raise HTTPException(status_code=404, detail="No short link found")

    link.clicks += 1
    session.add(link)
    session.commit()

    try:
        cache.set(cache_key, link.original_url, ex=3600)
    except redis.RedisError:
        pass

    return RedirectResponse(
        url=link.original_url,
        status_code=status.HTTP_307_TEMPORARY_REDIRECT,
    )