from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.routers import auth, links


app = FastAPI(title="FlashLink API")

app.include_router(auth.router)
app.include_router(links.router)

@app.get("/")
def health_check():
  return {"status": "healthy", "service": "FlashLink"}


  




