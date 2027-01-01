from fastapi import FastAPI, Depends, HTTPException
import models
from models import Todos,Users
from database import engine, SessionLocal
from typing import Annotated, Optional
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse
from router import auth
from router.auth import get_current_user
from router import admin

app = FastAPI()


class Todo(BaseModel):
    title: str
    description: str = Field(max_length=100)
    priority: int = Field(ge=0, le=5)
    completed: bool = False


class TodoUpdate(BaseModel):
    title: Optional[str] = Field(default=None)
    description: Optional[str] = Field(default=None, max_length=100)
    priority: Optional[int] = Field(default=None, ge=0, le=5)
    completed: Optional[bool] = None


models.Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(admin.router)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


# read todos
@app.get("/viewtodo")
def read_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authebtiction Failed")

    return db.query(Todos).filter(Todos.owner_id == user.get("id")).all()


# read spcific todos
@app.get("/todo/{todo_id}")
def read_spcific_todos(user: user_dependency, db: db_dependency, todo_id: int):
    if user is None:
        raise HTTPException(status_code=401, detail="Authebtiction Failed")

    spcific_todo = (
        db.query(Todos)
        .filter(Todos.owner_id == user.get("id"))
        .filter(Todos.id == todo_id)
        .first()
    )
    if spcific_todo is not None:
        return spcific_todo
    else:
        raise HTTPException(status_code=404, detail="To do not found")


# create
@app.post("/create/")
def create_todo(user: user_dependency, db: db_dependency, new_todo: Todo):
    if user is None:
        raise HTTPException(status_code=401, detail="Faild Authentacation")
    todo_model = Todos(**new_todo.model_dump(), owner_id=user.get("id"))
    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)

    return JSONResponse(
        status_code=201,
        content={
            "message": "Todo created successfully",
            "id": todo_model.id,
            "title": todo_model.title,
        },
    )


# edit data
@app.put("/edit/{todo_id}")
def update_todos(
    user: user_dependency, db: db_dependency, todo_id: int, update_todo: TodoUpdate
):
    if user is None:
        raise HTTPException(status_code=401, detail="Faild Authentacation")

    todo = (
        db.query(Todos)
        .filter(Todos.owner_id == user.get("id"))
        .filter(Todos.id == todo_id)
        .first()
    )

    if todo is None:
        raise HTTPException(status_code=404, detail="to do not found")
    update_data = update_todo.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(todo, key, value)

    db.commit()
    db.refresh(todo)
    return JSONResponse(
        status_code=200, content={"message": "to do update successfully"}
    )


# delete
@app.delete("/delete/{todo_id}")
def delete_todos(user: user_dependency, db: db_dependency, todo_id: int):

    if user is None:
        raise HTTPException(status_code=401, detail="Faild Authentacation")

    todo = (
        db.query(Todos)
        .filter(Todos.owner_id == user.get("id"))
        .filter(Todos.id == todo_id)
        .first()
    )

    if todo is None:
        raise HTTPException(status_code=404, detail="to do not found")
    db.query(Todos).filter(Todos.id == todo_id).delete()
    db.commit()
    return JSONResponse(
        status_code=200, content={"message": "to do deleted successfully"}
    )


