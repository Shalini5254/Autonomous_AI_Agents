import time
import redis
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.exc import IntegrityError
from ...core.security import passwords, access_token, new_refresh, fingerprint
from ...core.config import settings
from ...database.session import get_db
from ...models import User, Workspace, Member, RefreshToken
from ...schemas import Register, Login, Refresh, Tokens, UserOut, Name
from ..deps import current_user

router = APIRouter()

def throttle(email):
    try:
        r = redis.from_url(settings.redis_url, socket_connect_timeout=1)
        n = r.incr(f"login:{email}")
        if n == 1:
            r.expire(f"login:{email}", 300)
    except redis.RedisError:
        return  # stay usable if Redis is down
    if n > 10:
        raise HTTPException(429, "Too many attempts. Wait 5 minutes.")

def issue(db, user_id):
    raw, hashed = new_refresh()
    db.add(RefreshToken(user_id=user_id, token_hash=hashed, expires_at=int(time.time()) + 14 * 86400))
    db.commit()
    return Tokens(access_token=access_token(user_id), refresh_token=raw)

@router.post("/auth/register", response_model=Tokens, status_code=201)
def register(b: Register, db=Depends(get_db)):
    user = User(email=b.email.lower(), name=b.name, password_hash=passwords.hash(b.password))
    ws = Workspace(name=f"{b.name}'s workspace"[:80], kind="personal")
    try:
        db.add_all([user, ws])
        db.flush()
    except IntegrityError:
        raise HTTPException(409, "Email already registered")
    db.add(Member(workspace_id=ws.id, user_id=user.id, role="owner"))
    return issue(db, user.id)

@router.post("/auth/login", response_model=Tokens)
def login(b: Login, db=Depends(get_db)):
    throttle(b.email.lower())
    user = db.scalar(select(User).filter_by(email=b.email.lower()))
    if not user or not passwords.verify(b.password, user.password_hash):
        raise HTTPException(401, "Wrong email or password")
    return issue(db, user.id)

def consume(db, raw):
    # delete-and-return makes each refresh token single use
    return db.execute(delete(RefreshToken).where(RefreshToken.token_hash == fingerprint(raw))
                      .returning(RefreshToken.user_id, RefreshToken.expires_at)).first()

@router.post("/auth/refresh", response_model=Tokens)
def refresh(b: Refresh, db=Depends(get_db)):
    row = consume(db, b.refresh_token)
    if not row or row.expires_at < time.time():
        raise HTTPException(401, "Sign in again")
    return issue(db, row.user_id)

@router.post("/auth/logout", status_code=204)
def logout(b: Refresh, db=Depends(get_db)):
    consume(db, b.refresh_token)
    db.commit()

@router.get("/auth/me", response_model=UserOut)
@router.get("/users/me", response_model=UserOut)
def me(user=Depends(current_user)):
    return user

@router.patch("/users/me", response_model=UserOut)
def update_me(b: Name, user=Depends(current_user), db=Depends(get_db)):
    user.name = b.name
    db.commit()
    return user
