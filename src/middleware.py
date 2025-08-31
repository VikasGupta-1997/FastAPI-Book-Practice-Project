from fastapi import FastAPI, Request, Response
import time
import logging
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

logger = logging.getLogger('uvicorn.access')
logger.disabled = True

# Explicitly configure root logging
# logging.basicConfig(level=logging.WARNING)

# logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)


def register_middleware(app: FastAPI):
    @app.middleware('http')
    async def _(request: Request, call_next):
        start_time = time.time()
        response: Response = await call_next(request)
        duration = time.time() - start_time
        logger.info(
            f"{request.client.host}:{request.client.port} "
            f"{request.method} {request.url.path} "
            f"{response.status_code} "
            f"completed in {duration:.2f}s"
        )
        return response
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins = ["*"],
        allow_methods = ["*"],
        allow_headers = ["*"],
        allow_credentials = True
    )

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=["localhost", "127.0.0.1"]
    )
    