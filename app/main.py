import os

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette import status
from app.core.security import verify_api_key
from app.core.database import engine,Base
from app.models import item, order_item
from app.models import order
from app.api import items
from app.api import orders



def create_app() -> FastAPI:
    app = FastAPI(title="Inventory & Orders API", dependencies=[Depends(verify_api_key)])
    app.include_router(items.router)
    app.include_router(orders.router)

    @app.exception_handler(RequestValidationError)
    def validation_exception_handler(_: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": exc.errors()},
        )

    @app.exception_handler(Exception)
    def unhandled_exception_handler(_: Request, __: Exception):
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"},
        )

    #auto-create tables unless explicitly disabled.
    if os.getenv("APP_AUTO_CREATE_TABLES", "1") == "1":
        Base.metadata.create_all(bind=engine)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    return app


app = create_app()