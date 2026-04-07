
from fastapi import FastAPI
from src.config import settings

import uvicorn
import asyncio

from src.author import router as author_router
from src.book import router as book_router

app = FastAPI(
    title="my ddd project",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json",
)

app.include_router(author_router, prefix="/api/v1")
app.include_router(book_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "API работает", "docs": "/docs"}

if __name__ == '__main__':
    uvicorn.run(app, host="localhost", port=8000, reload=True)