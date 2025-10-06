# post.py
from datetime import datetime
from typing import Any, Dict, List
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException, status
from pymongo.errors import PyMongoError


def _to_object_id(id_str: str) -> ObjectId:
    try:
        return ObjectId(id_str)
    except (InvalidId, TypeError):
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="ID inválido")

def _serialize_post(doc: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "id": str(doc["_id"]),
        "title": doc["title"],
        "content": doc["content"],
        "created": doc["created"].isoformat(),
    }

def create_post(db, *, title: str, content: str) -> Dict[str, Any]:
    try:
        new_doc = {"title": title, "content": content, "created": datetime.now()}
        result = db["post"].insert_one(new_doc)
        created = db["post"].find_one({"_id": result.inserted_id})
        return _serialize_post(created)
    except PyMongoError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

def list_posts(db) -> List[Dict[str, Any]]:
    try:
        docs = db["post"].find().sort("created", -1)
        return [_serialize_post(d) for d in docs]
    except PyMongoError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

def get_post(db, post_id: str) -> Dict[str, Any]:
    oid = _to_object_id(post_id)
    try:
        doc = db["post"].find_one({"_id": oid})
        if not doc:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El objeto no existe")
        return _serialize_post(doc)
    except PyMongoError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

def update_post(db, post_id: str, *, title: str, content: str) -> Dict[str, Any]:
    oid = _to_object_id(post_id)
    try:
        existing = db["post"].find_one({"_id": oid})
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El objeto no existe")

        update_data = {"title": title, "content": content}
        db["post"].update_one({"_id": oid}, {"$set": update_data})

        updated = db["post"].find_one({"_id": oid})
        return _serialize_post(updated)
    except PyMongoError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

def delete_post(db, post_id: str) -> Dict[str, Any]:
    oid = _to_object_id(post_id)
    try:
        existing = db["post"].find_one({"_id": oid})
        if not existing:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="El objeto no existe")

        db["post"].delete_one({"_id": oid})
        return {"message": "Post eliminado correctamente"}
    except PyMongoError as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
