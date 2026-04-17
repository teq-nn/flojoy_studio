from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from captain.routes import (
    key,
    test_profile,
    log,
    test_sequence,
    cloud,
    auth,
)
from captain.utils.config import origins

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(log.router)
app.include_router(key.router)
app.include_router(test_profile.router)
app.include_router(test_sequence.router)
app.include_router(cloud.router)
app.include_router(auth.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
