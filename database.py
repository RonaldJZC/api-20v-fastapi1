# database.py
import os
from typing import Generator
from pymongo import MongoClient

MONGODB_URI = os.getenv("mongodb+srv://ronald_user:Ronald123456@cluster0.bf7pafp.mongodb.net/")  # ej: "mongodb+srv://user:pass@cluster0.xxxx.mongodb.net/"
DB_NAME = os.getenv("DB_NAME", "api-20v")

_client: MongoClient | None = None

def _get_client() -> MongoClient:
    global _client
    if _client is None:
        if not MONGODB_URI:
            raise RuntimeError(
                "Falta MONGODB_URI. Define la variable de entorno (o .env) con la cadena de conexión de MongoDB Atlas."
            )
        _client = MongoClient(MONGODB_URI)
    return _client

def get_db() -> Generator:
    client = _get_client()
    try:
        db = client[DB_NAME]
        yield db
    finally:
        # No cerramos el cliente aquí para reutilizar la conexión durante el ciclo de vida del proceso.
        pass
