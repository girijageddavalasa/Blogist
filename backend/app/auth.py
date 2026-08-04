import asyncio
from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
import jwt
from bson import ObjectId
from fastapi import Cookie, Depends, HTTPException, Request
from motor.motor_asyncio import AsyncIOMotorDatabase

from .config import Settings, get_settings
from .database import get_database


async def hash_password(password: str) -> str:
    return (await asyncio.to_thread(bcrypt.hashpw, password.encode(), bcrypt.gensalt(12))).decode()


async def verify_password(password: str, password_hash: str) -> bool:
    return await asyncio.to_thread(bcrypt.checkpw, password.encode(), password_hash.encode())


def create_token(user_id: ObjectId, settings: Settings) -> str:
    expires = datetime.now(timezone.utc) + timedelta(days=1)
    return jwt.encode({"id": str(user_id), "exp": expires}, settings.secret, algorithm="HS256")


async def current_user_id(
    request: Request,
    channel_token: str | None = Cookie(default=None, alias="CHANNEL_TOKEN"),
    settings: Settings = Depends(get_settings),
    database: AsyncIOMotorDatabase[Any] = Depends(get_database),
) -> ObjectId:
    if not channel_token:
        raise HTTPException(status_code=401, detail="Login in required")
    try:
        payload = jwt.decode(channel_token, settings.secret, algorithms=["HS256"])
        user_id = ObjectId(payload["id"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Login Required") from None
    if not await database.users.find_one({"_id": user_id}):
        raise HTTPException(status_code=401, detail="Login Required")
    return user_id
