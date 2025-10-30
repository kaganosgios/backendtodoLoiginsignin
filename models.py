from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional

#kullanıcı modelimiz

class User(BaseModel):
    name: str
    email: EmailStr
    password: str #bunu sifrelicez string de ols sifrelicezburayı

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Task(BaseModel):
    user_id: str
    title: str
    description: Optional[str] = None
    status: Optional[str] = "pending"
    created_at: datetime = datetime.utcnow()    