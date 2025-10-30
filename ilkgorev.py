from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr
from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
DB_NAME = os.getenv("DB_NAME")
client = MongoClient(MONGO_URI)
db = client[DB_NAME]
users_collection = db["users"]

app = FastAPI(title="fastapi denemeleri")
 
class User(BaseModel):
    name: str
    email: EmailStr

@app.post("/users")
def create_user(user: User):
    if users_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="bu email zaten var")
    users_collection.insert_one(user.dict())
    return {"message": "kullanıcı basarıyla eklendş", "user": user}

@app.get("/users")
def get_users():
    users = list(users_collection.find({}, {"_id": 0}))
    return {"users": users}

@app.get("/users/{email}")
def get_user(email: str):
    user = users_collection.find_one({"email": email}, {"_id": 0})
    if not user:
        raise HTTPException(status_code=404, detail="kullanıcı bulunamadı")
    return user

@app.put("/users/{email}")
def update_user(email: str, updated_user: User):
    result = users_collection.update_one(
        {"email": email}, {"$set": {"name": updated_user.name, "email": updated_user.email}}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="kullanıcı bulunamadı")
    return {"message": "kullanıcı guncellenci"}

@app.delete("/users/{email}")
def delete_user(email: str):
    result = users_collection.delete_one({"email": email})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="kullanıcı bulunamadı")
    return {"message": "kullanıcı sildin"}
