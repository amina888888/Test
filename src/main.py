from fastapi import FastAPI
from contextlib import asynccontextmanager
from src.routers import router
from src.search_index import init_es_index, es_client

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_es_index()
    yield
    await es_client.close()

app = FastAPI(
    title="Search API",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(router)
