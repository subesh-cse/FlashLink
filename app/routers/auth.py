from fastapi import APIRouter, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from typing import Annotated
from sqlmodel import select
from app.rate_limit import rate_limit_login
from app.models import UserCreate, User, Token, UserRead
from app.database import SessionDep
from security import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(user_in: UserCreate, session: SessionDep):
  statement = select(User).where(User.email == user_in.email)
  existing_user = session.exec(statement).first()

  if existing_user:
    raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST,
      detail="Email already registered"
    )
  
  hash_pwd = hash_password(user_in.password)
  new_user = User(email= user_in.email, hashed_password = hash_pwd)

  session.add(new_user)
  session.commit()
  session.refresh(new_user)

  return new_user



@router.post("/login", response_model= Token, dependencies=[Depends(rate_limit_login)])
def login_user(form_data: Annotated[OAuth2PasswordRequestForm, Depends()] , session: SessionDep):
  statement = select(User).where(User.email == form_data.username)
  user = session.exec(statement).first()

  if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

  access_token = create_access_token(data={"sub": str(user.id)})
  return Token(access_token=access_token, token_type="bearer")