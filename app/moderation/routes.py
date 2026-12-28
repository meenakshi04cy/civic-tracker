from typing import Literal

from fastapi import APIRouter, Depends, HTTPException

from app.auth.security import moderator
from app.db import get_conn

# Every route here needs a moderator
router = APIRouter(prefix="/moderation", tags=["moderation"],
                   dependencies=[Depends(moderator)])


@router.get("/pending")
def pending(conn=Depends(get_conn)):
    return conn.execute(
        """SELECT i.id, i.category, i.description,
                  array_remove(array_agg(m.id), NULL) AS photo_ids
           FROM issues i LEFT JOIN media m ON m.issue_id = i.id
           WHERE i.status = 'pending'
           GROUP BY i.id ORDER BY i.id"""
    ).fetchall()


@router.patch("/issues/{issue_id}")
def set_status(issue_id: int, status: Literal["open", "resolved", "rejected"],
               conn=Depends(get_conn)):
    row = conn.execute(
        "UPDATE issues SET status = %s WHERE id = %s RETURNING id, status",
        (status, issue_id),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Issue not found")
    return row


@router.patch("/photos/{photo_id}")
def set_photo(photo_id: int, is_public: bool, conn=Depends(get_conn)):
    row = conn.execute(
        "UPDATE media SET is_public = %s WHERE id = %s RETURNING id, is_public",
        (is_public, photo_id),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Photo not found")
    return row