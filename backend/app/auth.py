import firebase_admin
from firebase_admin import auth, credentials
from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
import json
import os

load_dotenv()

firebase_credentials_json = os.getenv("FIREBASE_CREDENTIALS_JSON")
firebase_credentials_path = os.getenv("FIREBASE_CREDENTIALS")

if firebase_credentials_json:
    credentials_json = json.loads(firebase_credentials_json)
    cred = credentials.Certificate(credentials_json)
elif firebase_credentials_path:
    with open(firebase_credentials_path, "r") as file:
        try:
            credentials_json = json.load(file)
            cred = credentials.Certificate(credentials_json)
        except json.JSONDecodeError as e:
            raise ValueError(f"ERROR: Invalid Firebase credentials JSON → {e}")
else:
    raise ValueError(
        "Set FIREBASE_CREDENTIALS (file path) or FIREBASE_CREDENTIALS_JSON (inline JSON)."
    )

firebase_admin.initialize_app(cred)

security = HTTPBearer()


async def verify_firebase_token(token: HTTPAuthorizationCredentials = Security(security)):
    """Verify Firebase ID Token and extract user info"""
    try:
        decoded_token = auth.verify_id_token(token.credentials)
        return decoded_token
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid authentication token")


async def check_role(required_role: str, token: dict = Depends(verify_firebase_token)):
    """Check if user has the required role"""
    user_role = token.get("role")
    if not user_role or user_role != required_role:
        raise HTTPException(status_code=403, detail="Insufficient permissions")
    return token


def require_role(required_role: str):
    async def _require_role(token: dict = Depends(verify_firebase_token)):
        return await check_role(required_role, token)

    return _require_role
