import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.db import engine, Base
from app.routers import proxies, forward

# Create DB tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="RateGate", description="A minimal rate-limiting reverse proxy.")

app.include_router(proxies.router)
app.include_router(forward.router)

# Mount static files
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if not os.path.exists(static_dir):
    os.makedirs(static_dir)

app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def read_root():
    return FileResponse(os.path.join(static_dir, "index.html"))
