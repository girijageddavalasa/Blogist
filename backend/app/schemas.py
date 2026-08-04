from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str = Field(min_length=5)
    password: str = Field(min_length=5)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=5)


class BlogRequest(BaseModel):
    title: str
    description: str = Field(max_length=200)
    body: str
    status: Literal["public", "private"] = "private"
