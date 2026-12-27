import uuid
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from sqlalchemy import select
from ..core.security import read_token
from ..database.session import get_db
from ..models import User, Member

bearer = HTTPBearer()

def current_user(c=Depends(bearer), db=Depends(get_db)):
    try:
        user = db.get(User, read_token(c.credentials))
    except (jwt.InvalidTokenError, KeyError, ValueError):
        user = None
    if not user:
        raise HTTPException(401, "Invalid or expired token")
    return user

def check_member(db, workspace_id: uuid.UUID, user, owner=False):
    m = db.scalar(select(Member).filter_by(workspace_id=workspace_id, user_id=user.id))
    if not m:
        raise HTTPException(404, "Not found")  # do not reveal other workspaces
    if owner and m.role != "owner":
        raise HTTPException(403, "Owner role required")
