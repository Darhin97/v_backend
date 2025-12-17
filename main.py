from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from scalar_fastapi import get_scalar_api_reference

from db.base import Base
from db.db import engine
from routes import auth, upload, video


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Import models and create tables
    from db.models.user import User
    from db.models.video import Video

    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    docs_url=None,
    redoc_url=None,
    lifespan=lifespan,
)

origins = ["http://localhost:3000", "http://localhost"]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# adding routes
app.include_router(auth.router, prefix="/auth")
app.include_router(upload.router, prefix="/upload/video")
app.include_router(video.router, prefix="/videos")


@app.get("/")
async def root():
    return {
        "message": "Hello World!!",
    }


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}


@app.get("/docs", include_in_schema=False)
async def get_scalar():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="Scalar API",
    )
