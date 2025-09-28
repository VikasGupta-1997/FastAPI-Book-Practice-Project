from fastapi import FastAPI, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
from src.auth.routes import auth_router
from src.book.routes import book_router
from src.tags.routes import tag_router
from src.db.main import init_db
from src.middleware import register_middleware
from src.errors import register_errors
import warnings
from sqlalchemy.exc import SAWarning

# Suppress SQLAlchemy relationship overlap warnings
warnings.filterwarnings("ignore", category=SAWarning)

version = "v1"

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

def create_app() -> FastAPI:
    app = FastAPI(
        title="Bookly Prac",
        description="This is a bookly practice app",
        version=version,
        lifespan=lifespan
    )
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
    
    app.include_router(auth_router, prefix="/api/{version}/auth", tags=['auths'])
    app.include_router(book_router, prefix="/api/{version}/book", tags=['books'])
    app.include_router(tag_router, prefix="/api/{version}/tag", tags=['tags'])
    return app



app = create_app()

register_middleware(app)
register_errors(app)

@app.exception_handler(500)
async def internal_server_error(request, exc):
    return JSONResponse(
        content={
            "message": "Oops! something went wrong",
            "error_code": "server_error"
        },
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
    )

