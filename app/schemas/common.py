from pydantic import BaseModel
from typing import Optional, Any
from enum import Enum

class ExternalService(str, Enum):
    cats = "cats"
    cat_facts = "cat_facts"
    cat_breeds = "cat_breeds"

class ProcessRequest(BaseModel):
    data: dict

class ProcessResponse(BaseModel):
    ok: bool
    status_code: int
    data: Optional[Any]
    error: Optional[str]

class UserCreate(BaseModel):
    username: str
    password: str

class UserLogin(BaseModel):
    username: str
    password: str
