from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Response
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError

from ..auth import create_token, current_user_id, hash_password, verify_password
from ..config import Settings, get_settings
from ..database import get_database
from ..schemas import LoginRequest, RegisterRequest
from ..serializers import user_document

router = APIRouter(prefix="/auth", tags=["auth"])


def set_auth_cookie(response: Response, token: str, settings: Settings) -> None:
    response.set_cookie("CHANNEL_TOKEN", token, max_age=7 * 60 * 60, httponly=True,
                        secure=settings.cookie_secure, samesite="lax")


@router.post("/register", status_code=201)
async def register(payload: RegisterRequest, response: Response,
                   database: AsyncIOMotorDatabase[Any] = Depends(get_database),
                   settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    email = str(payload.email).lower()
    if await database.users.find_one({"email": email}):
        raise HTTPException(409, "User exists with this Email")
    if await database.users.find_one({"username": payload.username}):
        raise HTTPException(409, "User exists with this Username")
    now = datetime.now(timezone.utc)
    document = {"email": email, "username": payload.username,
                "password": await hash_password(payload.password), "createdAt": now, "updatedAt": now}
    try:
        result = await database.users.insert_one(document)
    except DuplicateKeyError:
        raise HTTPException(409, "User already exists") from None
    document["_id"] = result.inserted_id
    set_auth_cookie(response, create_token(result.inserted_id, settings), settings)
    return user_document(document)


@router.post("/login")
async def login(payload: LoginRequest, response: Response,
                database: AsyncIOMotorDatabase[Any] = Depends(get_database),
                settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    user = await database.users.find_one({"email": str(payload.email).lower()})
    if not user:
        raise HTTPException(401, "User does not exists, Register plz")
    if not await verify_password(payload.password, user["password"]):
        raise HTTPException(401, "User password does not match")
    set_auth_cookie(response, create_token(user["_id"], settings), settings)
    return user_document(user)


@router.get("/me")
async def me(user_id: ObjectId = Depends(current_user_id),
             database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, Any]:
    user = await database.users.find_one({"_id": user_id})
    return user_document(user)


@router.get("/logout")
async def logout(response: Response, settings: Settings = Depends(get_settings)) -> dict[str, str]:
    response.delete_cookie("CHANNEL_TOKEN", httponly=True, secure=settings.cookie_secure, samesite="lax")
    return {"message": "Logged out Successfully"}
