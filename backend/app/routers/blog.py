import math
import re
import unicodedata
from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from ..auth import current_user_id
from ..database import get_database
from ..schemas import BlogRequest
from ..serializers import blog_document

router = APIRouter(prefix="/blog", tags=["blog"])
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def slugify(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"^-|-$", "", re.sub(r"[^a-z0-9]+", "-", value))


async def populated(database: AsyncIOMotorDatabase[Any], blog: dict[str, Any]) -> dict[str, Any]:
    author = await database.users.find_one({"_id": blog["author"]})
    return blog_document(blog, author)


@router.get("")
@router.get("/")
async def all_blogs(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100),
                    database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, Any]:
    query = {"status": {"$ne": "private"}}
    total = await database.blogs.count_documents(query)
    total_pages = math.ceil(total / limit) if total else 0
    effective_page = min(page, total_pages) if total_pages else 1
    cursor = database.blogs.find(query).skip((effective_page - 1) * limit).limit(limit)
    blogs = [await populated(database, blog) async for blog in cursor]
    return {"blogs": blogs, "page": page, "limit": limit, "totalPages": total_pages}


@router.get("/my-blogs")
async def my_blogs(page: int = Query(1, ge=1), limit: int = Query(10, ge=1, le=100),
                   user_id: ObjectId = Depends(current_user_id),
                   database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, Any]:
    query = {"author": user_id}
    total = await database.blogs.count_documents(query)
    cursor = database.blogs.find(query).skip((page - 1) * limit).limit(limit)
    blogs = [blog_document(blog) async for blog in cursor]
    return {"blogs": blogs, "page": page, "limit": limit, "totalPages": math.ceil(total / limit)}


@router.get("/{slug}")
async def get_blog(slug: str, database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, Any]:
    if not SLUG_PATTERN.fullmatch(slug):
        raise HTTPException(400, "Slug Bad Request")
    blog = await database.blogs.find_one({"slug": slug})
    if not blog:
        raise HTTPException(404, "Blog not found")
    return await populated(database, blog)


@router.post("/create", status_code=201)
async def create_blog(payload: BlogRequest, user_id: ObjectId = Depends(current_user_id),
                      database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, str]:
    slug = slugify(payload.title)
    if not slug:
        raise HTTPException(400, "Blog Bad Request")
    if await database.blogs.find_one({"slug": slug}):
        raise HTTPException(409, "Blog with similar title exists")
    now = datetime.now(timezone.utc)
    document = {**payload.model_dump(), "slug": slug, "author": user_id, "like": 0,
                "createdAt": now, "updatedAt": now}
    try:
        await database.blogs.insert_one(document)
    except DuplicateKeyError:
        raise HTTPException(409, "Blog with similar title exists") from None
    return {"message": "Blog Created Successfully", "slug": slug}


@router.put("/{slug}")
async def update_blog(slug: str, payload: BlogRequest, user_id: ObjectId = Depends(current_user_id),
                      database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, str]:
    if not SLUG_PATTERN.fullmatch(slug):
        raise HTTPException(400, "Slug Bad Request")
    blog = await database.blogs.find_one_and_update(
        {"slug": slug, "author": user_id},
        {"$set": {"description": payload.description, "body": payload.body,
                  "status": payload.status, "updatedAt": datetime.now(timezone.utc)}},
        return_document=ReturnDocument.AFTER)
    if not blog:
        raise HTTPException(404, "Blog not found")
    return {"message": "Blog Updated Successfully", "slug": slug}


@router.delete("/{slug}")
async def delete_blog(slug: str, user_id: ObjectId = Depends(current_user_id),
                      database: AsyncIOMotorDatabase[Any] = Depends(get_database)) -> dict[str, str]:
    if not SLUG_PATTERN.fullmatch(slug):
        raise HTTPException(400, "Slug Bad Request")
    result = await database.blogs.delete_one({"slug": slug, "author": user_id})
    if not result.deleted_count:
        raise HTTPException(404, "Blog not found")
    return {"message": "Blog Deleted Successfully"}
