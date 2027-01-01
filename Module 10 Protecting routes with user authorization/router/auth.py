from fastapi import FastAPI, APIRouter, Depends, HTTPException
from pydantic import BaseModel
from models import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from typing import Annotated, Optional
from sqlalchemy.orm import Session
from database import engine, SessionLocal
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt, JWTError
from datetime import timedelta, datetime, timezone

router = APIRouter()

SECRET_KEY = "c084f65372919c178b0058320d2647b62762c33c20d32651920ab76adb236e82"
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
OAuth2_bearrer = OAuth2PasswordBearer(tokenUrl="login")


class CreateUsers(BaseModel):
    email: str
    username: str
    firstname: str
    lastname: str
    password: str
    role: str


def authenticate_user(username, password, db):

    user = db.query(Users).filter(Users.username == username).first()
    if user is None:
        return False
    if bcrypt_context.verify(password, user.hash_password):
        return user
    return False


# jwt token
def create_access_token(
    username: str, user_id: int, role: str, expires_date: timedelta
):
    encode = {"sub": username, "id": user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_date
    encode.update({"exp": expires})
    return jwt.encode(encode, SECRET_KEY, ALGORITHM)


# decode token
def get_current_user(token: Annotated[str, Depends(OAuth2_bearrer)]):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=(ALGORITHM))
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        role: str = payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(status_code=404, detail="User not found")
        return {"username": username, "id": user_id, "role": role}
    except:
        raise HTTPException(status_code=404, detail="user not found")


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


@router.post("/login")
def login_user(
    db: db_dependency, from_data: Annotated[OAuth2PasswordRequestForm, Depends()]
):
    user = authenticate_user(from_data.username, from_data.password, db)
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Authentication Failed",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = create_access_token(
        user.username, user.id, user.role, timedelta(minutes=30)
    )
    return {"access_token": token, "token_type": "bearer"}
