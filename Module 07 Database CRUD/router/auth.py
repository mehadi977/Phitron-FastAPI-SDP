from fastapi import FastAPI, APIRouter,Depends
from pydantic import BaseModel
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated, Optional
from sqlalchemy.orm import Session
from database import engine, SessionLocal


router = APIRouter()
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class CreateUsers(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    password: str
    role: str


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@router.post("/createuser/")
def create_users(db: db_dependency, new_user: CreateUsers):
    user_model = Users(
        email=new_user.email,
        username=new_user.username,
        firstname=new_user.firstname,
        lastname=new_user.lastname,
        hash_password=bcrypt_context.hash(new_user.password),
        role=new_user.role,
    )

    # return user_model
    db.add(user_model)
    db.commit()
    db.refresh(user_model)
    return JSONResponse(
        status_code=201, content={"message": " User created Successfully"}
    )
