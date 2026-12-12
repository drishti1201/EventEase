"""Password hashing, JWT handling and request dependencies."""
import hashlib, hmac, os, secrets, time
import jwt
from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPBearer
from .db import connect

SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
bearer = HTTPBearer()

def hash_password(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}:{digest.hex()}"

def verify_password(password, stored):
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)

def create_token(user_id):
    return jwt.encode({"sub": str(user_id), "exp": int(time.time()) + 86400}, SECRET, "HS256")

def get_db(request: Request):
    conn = connect(request.app.state.db_path)
    try:
        yield conn
    finally:
        conn.close()

def current_user(creds=Depends(bearer), db=Depends(get_db)):
    try:
        user_id = jwt.decode(creds.credentials, SECRET, ["HS256"])["sub"]
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or expired token")
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        raise HTTPException(401, "Unknown user")
    return user

def admin_user(user=Depends(current_user)):
    if not user["is_admin"]:
        raise HTTPException(403, "Admin only")
    return user
