from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.db.mongo import close_mongo_connection, connect_to_mongo
from app.routers import todos


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Connect once on startup, close once on shutdown.
    await connect_to_mongo(app)
    yield
    await close_mongo_connection(app)


app = FastAPI(lifespan=lifespan)

# Protected todo routes.
app.include_router(todos.router, prefix="/api/todos", tags=["todos"])


@app.get("/")
async def root() -> dict:
    # Basic health check endpoint.
    return {"message": "Todo API This for check."}


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    # Fallback handler for unexpected server errors.
    return JSONResponse(status_code=500, content={"detail": "Internal server error."})
