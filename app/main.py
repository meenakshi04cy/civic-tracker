from fastapi import Depends, FastAPI
import os

from app.auth.routes import router as auth_router
from app.db import get_conn
from app.issues.routes import router as issues_router
from app.media.routes import router as media_router
from app.moderation.routes import router as moderation_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="India Civic Tracker")
for router in (auth_router, issues_router, media_router, moderation_router):
    app.include_router(router)


@app.get("/health")
def health(conn=Depends(get_conn)):
    row = conn.execute("SELECT PostGIS_Version() AS v").fetchone()
    return {"status": "ok", "postgis": row["v"]}