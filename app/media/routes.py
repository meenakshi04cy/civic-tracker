import uuid
import io

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from fastapi.responses import FileResponse
from PIL import Image, ImageOps

from app.auth.security import current_user, moderator
from app.db import get_conn
from fastapi.responses import Response
from app.media.storage import load, save

router = APIRouter(tags=["media"])
MAX_BYTES = 5 * 1024 * 1024


@router.post("/issues/{issue_id}/photos", status_code=201)
def upload(issue_id: int, file: UploadFile,
           user=Depends(current_user), conn=Depends(get_conn)):
    owner = conn.execute(
        "SELECT reporter_id FROM issues WHERE id = %s", (issue_id,)
    ).fetchone()
    if owner is None or owner["reporter_id"] != user["id"]:
        raise HTTPException(404, "Issue not found")
    if file.size > MAX_BYTES:
        raise HTTPException(413, "Photo must be under 5 MB")
    try:
        img = Image.open(file.file, formats=["JPEG", "PNG"])
        img = ImageOps.exif_transpose(img).convert("RGB")
    except (OSError, Image.DecompressionBombError):
        raise HTTPException(400, "Send a JPEG or PNG photo")
    img.thumbnail((1600, 1600))
    img.info.clear()  # drop metadata such as GPS position
    out = io.BytesIO()
    name = f"{uuid.uuid4().hex}.jpg"
    img.save(out, "JPEG")
    save(name, out.getvalue())
    
    
    return conn.execute(
        "INSERT INTO media (issue_id, filename) VALUES (%s, %s) RETURNING id",
        (issue_id, name),
    ).fetchone()


@router.get("/photos/{photo_id}")
def public_photo(photo_id: int, conn=Depends(get_conn)):
    row = conn.execute(
        """SELECT m.filename FROM media m JOIN issues i ON i.id = m.issue_id
           WHERE m.id = %s AND m.is_public AND i.status IN ('open','resolved')""",
        (photo_id,),
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Photo not found")
    return Response(load(row["filename"]), media_type="image/jpeg")


@router.get("/moderation/photos/{photo_id}", dependencies=[Depends(moderator)])
def review_photo(photo_id: int, conn=Depends(get_conn)):
    row = conn.execute(
        "SELECT filename FROM media WHERE id = %s", (photo_id,)
    ).fetchone()
    if row is None:
        raise HTTPException(404, "Photo not found")
    return Response(load(row["filename"]), media_type="image/jpeg")