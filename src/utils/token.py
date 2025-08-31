from jose import jwt, JWTError
from datetime import datetime, timedelta
from src.config.settings import Config
import uuid

# --- Access Token ---
def create_verification_token(user_id: str, extra_payload: dict = None, expire_min: int = 2) -> str:
    expire_in = datetime.utcnow() + timedelta(minutes=expire_min)
    payload = { "sub": str(user_id), "exp": expire_in }
    if extra_payload:
        payload.update(extra_payload)
    return jwt.encode(payload, Config.SECRET_KEY, algorithm=Config.ALGORITHM)

def decode_verification_token(token: str):
    try:
        payload = jwt.decode(token, Config.SECRET_KEY, algorithms=[Config.ALGORITHM])
        return payload.get('sub')
    except JWTError:
        return None
    
# --- Refresh Token (opaque UUID) ---
def create_refresh_token() -> str:
    return str(uuid.uuid4())