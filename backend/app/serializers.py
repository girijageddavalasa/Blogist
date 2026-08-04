from datetime import datetime, timezone
from typing import Any


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    return value.isoformat().replace("+00:00", "Z")


def user_document(document: dict[str, Any]) -> dict[str, Any]:
    return {
        "_id": str(document["_id"]),
        "username": document["username"],
        "email": document["email"],
        "createdAt": _iso(document.get("createdAt")),
        "updatedAt": _iso(document.get("updatedAt")),
    }


def blog_document(document: dict[str, Any], author: dict[str, Any] | None = None) -> dict[str, Any]:
    result = {
        "_id": str(document["_id"]),
        "title": document["title"],
        "slug": document["slug"],
        "description": document["description"],
        "body": document.get("body", ""),
        "author": user_document(author) if author else str(document["author"]),
        "status": document.get("status", "private"),
        "like": document.get("like", 0),
        "createdAt": _iso(document.get("createdAt")),
        "updatedAt": _iso(document.get("updatedAt")),
    }
    return result
