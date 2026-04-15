import uuid

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from backend.apps.kid_basketball.main import create_app as create_kid_basketball_app

structlog.configure()
logger = structlog.get_logger()

app = FastAPI(title="Engineering Hub Multi-App Gateway")
kid_basketball_app = create_kid_basketball_app()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/kid_basketball", kid_basketball_app)


@app.middleware("http")
async def add_trace_id(request: Request, call_next):
    trace_id = request.headers.get("X-Trace-Id", str(uuid.uuid4()))
    with structlog.contextvars.bound_contextvars(trace_id=trace_id):
        response = await call_next(request)
        response.headers["X-Trace-Id"] = trace_id
        return response


@app.get("/health")
async def health_check():
    return {"status": "ok", "apps": ["kid_basketball"]}
