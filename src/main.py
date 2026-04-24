
from fastapi import FastAPI
from src.config import settings

import uvicorn
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.db import init_db

from src.author import router as author_router
from src.book import router as book_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Действия при запуске
    await init_db()
    yield

app = FastAPI(
    title="my ddd project",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.include_router(author_router, prefix="/api/v1")
app.include_router(book_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "API работает", "docs": "/docs"}

if __name__ == '__main__':
    uvicorn.run(app, host="localhost", port=8000, reload=True)