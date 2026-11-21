from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routers import auth, links
from app.database import create_db_and_tables


@asynccontextmanager
async def lifespan(app: FastAPI):
  create_db_and_tables()
  yield


app = FastAPI(title="FlashLink API", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(links.router)

@app.get("/")
def health_check():
  return {"status": "healthy", "service": "FlashLink"}


  




