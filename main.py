# main.py
from fastapi import FastAPI, Depends, HTTPException, status, Path, Form, Response, Cookie
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional

from database import get_db
import post as post_service


app = FastAPI(title="API de Posts (refactor)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===========
#   Esquemas
# ===========
class PostIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=20)
    content: str = Field(..., min_length=1, max_length=255)

class PostOut(BaseModel):
    id: str
    title: str
    content: str
    created: str

# ======================
#     Endpoints Posts
# ======================
@app.get("/", tags=["Health"])
def root():
    return {"message": "OK"}

@app.post("/post/create-json-data", response_model=PostOut, tags=["Posts"])
def create_one_post_json_data(payload: PostIn, db=Depends(get_db)):
    try:
        return post_service.create_post(db, title=payload.title, content=payload.content)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@app.post("/post/create-form-data", response_model=PostOut, tags=["Posts"])
def create_one_post_form_data(
    title: str = Form(..., min_length=1, max_length=20),
    content: str = Form(..., min_length=1, max_length=255),
    db=Depends(get_db),
):
    try:
        return post_service.create_post(db, title=title, content=content)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@app.get("/post", response_model=List[PostOut], tags=["Posts"])
def get_all_posts(db=Depends(get_db)):
    try:
        return post_service.list_posts(db)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# Path validado a 24 caracteres hex (como en clase)
@app.get("/post/{post_id}", response_model=PostOut, tags=["Posts"])
def get_one_post(
    post_id: str = Path(..., min_length=24, max_length=24, regex="^[0-9a-fA-F]{24}$", title="ID del post"),
    db=Depends(get_db),
):
    try:
        return post_service.get_post(db, post_id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@app.patch("/post/edit/{post_id}", response_model=PostOut, tags=["Posts"])
def edit_one_post(
    post_id: str = Path(..., min_length=24, max_length=24, regex="^[0-9a-fA-F]{24}$"),
    payload: PostIn = ...,
    db=Depends(get_db),
):
    try:
        return post_service.update_post(db, post_id, title=payload.title, content=payload.content)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

@app.delete("/post/delete/{post_id}", tags=["Posts"])
def delete_one_post(
    post_id: str = Path(..., min_length=24, max_length=24, regex="^[0-9a-fA-F]{24}$"),
    db=Depends(get_db),
):
    try:
        return post_service.delete_post(db, post_id)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# ======================
#      Cookies (extra)
# ======================
@app.post("/cookies/set", tags=["Cookies"])
def set_cookie(response: Response, value: str = Form(..., min_length=1)):
    response.set_cookie(key="demo_cookie", value=value, httponly=True, samesite="Lax")
    return {"message": "Cookie guardada", "value": value}

@app.get("/cookies/get", tags=["Cookies"])
def get_cookie(demo_cookie: Optional[str] = Cookie(None)):
    return {"cookie": demo_cookie}

@app.delete("/cookies/clear", tags=["Cookies"])
def clear_cookie(response: Response):
    response.delete_cookie("demo_cookie")
    return {"message": "Cookie eliminada"}
