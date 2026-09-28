from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from pymongo import MongoClient
from bson import ObjectId
from prometheus_fastapi_instrumentator import Instrumentator
import os
app = FastAPI()

# Exposes request count, latency and status codes on /metrics for Prometheus
Instrumentator().instrument(app).expose(app)

mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
client = MongoClient(mongo_url)
db = client["task_database"]
tasks_collection = db["tasks"]

# Data model
class Task(BaseModel):
    title: str
    description: str


def to_object_id(task_id: str):
    if not ObjectId.is_valid(task_id):
        raise HTTPException(status_code=400, detail="Invalid task id")

    return ObjectId(task_id)



@app.get("/")
def root():
    return {
        "service": "Task Service",
        "status": "ok",
        "endpoints": ["/health", "/tasks", "/docs"]
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/tasks")
def create_task(task: Task):

    new_task = {
        "title": task.title,
        "description": task.description
    }

    result = tasks_collection.insert_one(new_task)

    new_task["id"] = str(result.inserted_id)
    del new_task["_id"]

    return new_task

@app.get("/tasks")
def list_tasks():

    tasks = []

    for task in tasks_collection.find():
        task["id"] = str(task["_id"])
        del task["_id"]

        tasks.append(task)

    return {"tasks": tasks}

@app.get("/tasks/{task_id}")
def get_task(task_id: str):

    task = tasks_collection.find_one(
        {"_id": to_object_id(task_id)}
    )

    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")

    task["id"] = str(task["_id"])
    del task["_id"]

    return task

@app.put("/tasks/{task_id}")
def update_task(task_id: str, updated_task: Task):

    result = tasks_collection.update_one(
        {"_id": to_object_id(task_id)},
        {
            "$set": {
                "title": updated_task.title,
                "description": updated_task.description
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    updated = tasks_collection.find_one(
        {"_id": to_object_id(task_id)}
    )

    updated["id"] = str(updated["_id"])
    del updated["_id"]

    return updated


@app.delete("/tasks/{task_id}")
def delete_task(task_id: str):

    result = tasks_collection.delete_one(
        {"_id": to_object_id(task_id)}
    )

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Task not found")

    return {
        "message": "Task deleted successfully",
        "task_id": task_id
    }