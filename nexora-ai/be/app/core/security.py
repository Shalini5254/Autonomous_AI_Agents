import hashlib, secrets, time, uuid
import jwt
from pwdlib import PasswordHash
from .config import settings

passwords = PasswordHash.recommended()

def access_token(user_id):
    return jwt.encode({"sub": str(user_id), "exp": int(time.time()) + 900}, settings.secret_key, "HS256")

def read_token(token):
    return uuid.UUID(jwt.decode(token, settings.secret_key, ["HS256"])["sub"])

def new_refresh():
    raw = secrets.token_urlsafe(48)
    return raw, fingerprint(raw)

def fingerprint(raw):
    return hashlib.sha256(raw.encode()).hexdigest()
