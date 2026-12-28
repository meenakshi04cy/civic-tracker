from fastapi import APIRouter, Depends, HTTPException, Query

from app.auth.security import current_user
from app.db import get_conn
from app.issues.models import IssueIn

router = APIRouter(prefix="/issues", tags=["issues"])

COLUMNS = """id, category, description, status, created_at,
    ST_Y(location::geometry) AS lat, ST_X(location::geometry) AS lng"""


@router.post("", status_code=201)
def create_issue(issue: IssueIn, user=Depends(current_user), conn=Depends(get_conn)):
    # PostGIS takes longitude first, then latitude
    return conn.execute(
        f"""INSERT INTO issues (category, description, location, reporter_id)
            VALUES (%s, %s, ST_MakePoint(%s, %s)::geography, %s)
            RETURNING {COLUMNS}""",
        (issue.category, issue.description, issue.lng, issue.lat, user["id"]),
    ).fetchone()


@router.get("")
def nearby(
    lat: float = Query(ge=-90, le=90),
    lng: float = Query(ge=-180, le=180),
    radius: int = Query(1000, ge=1, le=20000),  # metres
    category: str | None = None,
    conn=Depends(get_conn),
):
    return conn.execute(
        f"""SELECT {COLUMNS} FROM issues
            WHERE status IN ('open', 'resolved')
              AND ST_DWithin(location, ST_MakePoint(%s, %s)::geography, %s)
              AND (%s::text IS NULL OR category = %s)
            ORDER BY created_at DESC LIMIT 100""",
        (lng, lat, radius, category, category),
    ).fetchall()


@router.get("/{issue_id}")
def get_issue(issue_id: int, conn=Depends(get_conn)):
    row = conn.execute(
        f"""SELECT {COLUMNS} FROM issues
            WHERE id = %s AND status IN ('open', 'resolved')""",
        (issue_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Issue not found")
    return row