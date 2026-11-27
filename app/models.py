from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel
from pydantic import HttpUrl

class User(SQLModel, table=True):
  id: Optional[int] = Field(default=None, primary_key=True)
  email: str = Field(unique=True, index=True)
  hashed_password: str

class Link(SQLModel, table=True):
  id: Optional[int] = Field(default=None, primary_key=True)
  original_url: str = Field(index=True)
  short_code: Optional[str] = Field(default=None, index=True, unique=True)
  created_at: datetime = Field(
      default_factory=lambda: datetime.now(timezone.utc)
  )
  user_id: Optional[int] = Field(default=None, foreign_key="user.id", index=True)
  clicks: int = Field(default=0)
  expires_at: datetime | None = Field(default=None)
  
class UserCreate(SQLModel):
  email: str 
  password: str

class LinkCreate(SQLModel):
  original_url: HttpUrl

class UserRead(SQLModel):
  id : int
  email: str

class Token(SQLModel):
  access_token: str
  token_type: str = "bearer"
  





