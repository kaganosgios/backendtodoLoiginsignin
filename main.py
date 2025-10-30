from fastapi import FastAPI, HTTPException
from models import User, UserLogin
from database import db
from utils import hash_password, verify_password
from models import Task
from typing import Optional
from bson import ObjectId
from fastapi import Query



app = FastAPI(title="user task api modeli")

user_collection = db["users"]
tasks_collection = db["tasks"]


@app.post("/register")
def register_user(user: User):
    if user_collection.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already registered")
    
    hashed_pwd = hash_password(user.password)
    user_data = {
        "name": user.name,
        "email": user.email,
        "password": hashed_pwd
    }
    
    user_collection.insert_one(user_data)
    return {"message": "kullanıcı olusturdulu AFERIN", "user": {"name": user.name, "email": user.email}}

@app.post("/login")
def login_user(user: UserLogin):

    #kullanıcı kontrolu yapmamiz laziö

    existing_user = user_collection.find_one({"email": user.email})
    if not existing_user:
        raise HTTPException(status_code=400, detail="boyle biri yok aga")
    
    if not verify_password(user.password, existing_user["password"]):
        raise HTTPException(status_code=400, detail="yanlis sifre aga")     
    
    return {"message": "giris basarili", "user": {"name": existing_user["name"], "email": existing_user["email"]}}

@app.post("/tasks")
def create_task(task: Task):

    existing_user = user_collection.find_one({"_id": ObjectId(task.user_id)})
    if not existing_user:
        raise HTTPException(status_code=400, detail="bu user id yok aga")
    
    task_data = task.dict()
    result = tasks_collection.insert_one(task_data)
    return {"message": "gorev olusturuldu", "task_id": str(result.inserted_id)}

@app.get("/tasks")
def get_tasks(status: Optional[str] = None, user_id: Optional[str] = None,sort_by: Optional[str] = None
):
    query = {}
    if status:
        query["status"] = status
    if user_id:
        query["user_id"] = user_id
    
    sort_order = [("created_at", -1)] if sort_by == "created_at" else None
    cursor = tasks_collection.find(query, {"_id": 0})

    if sort_order:
        cursor = cursor.sort(sort_order)

    tasks = list(cursor)
    return {"tasks": tasks}

@app.put("/tasks/{task_id}")
def update_task(task_id: str, updated_task: Task):
    result = tasks_collection.update_one(
        {"_id": ObjectId(task_id)},
        {"$set": updated_task.dict()}
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="gorev bulunamadi")
    return {"message": "gorev guncellendii"}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):
    result = tasks_collection.delete_one({"_id": ObjectId(task_id)})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="gorev bulunamadi!")
    return {"message": "gorev silindi"}