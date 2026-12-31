from fastapi import FastAPI, Depends, HTTPException, Query
import models
from models import Movie
from database import engine, SessionLocal, Base
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from typing import Annotated, Literal, Optional
from pydantic import BaseModel, Field

app = FastAPI()


class MovieCreate(BaseModel):
    movie_id: int
    title: str
    director: str
    genre: Literal["action", "comedy", "drama", "thriller"]
    duration: int = Field(gt=0)
    rating: float = Field(ge=0, le=5)


class MovieUpdate(BaseModel):
    title: Optional[str] = None
    director: Optional[str] = None
    genre: Optional[Literal["action", "comedy", "drama", "thriller"]] = None
    duration: Optional[int] = Field(default=None, gt=0)
    rating: Optional[float] = Field(default=None, ge=0, le=5)


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_dependency = Annotated[Session, Depends(get_db)]


@app.get("/movies")
def get_movies(db: Session = Depends(get_db)):
    movies = db.query(Movie).all()
    return movies


@app.get("/movies/sort")
def sort_movie(
    db: db_dependency,
    sort_by: Literal["duration", "rating"] = "rating",
    order: Literal["asc", "desc"] = "desc",
):
    sort_data = getattr(Movie, sort_by)
    if order == "asc":
        movies = db.query(Movie).order_by(sort_data.asc()).all()
    else:
        movies = db.query(Movie).order_by(sort_data.desc()).all()

    return movies


@app.get("/movies/{movie_id}")
def get_movies_by_id(movie_id: int, db: db_dependency):
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()

    if movie is not None:
        return movie
    raise HTTPException(status_code=404, detail="Movie not found!")


@app.post("/create_movies")
def create_movie(new_movie: MovieCreate, db: db_dependency):
    already_movie = db.query(Movie).filter(Movie.movie_id == new_movie.movie_id).first()

    if already_movie is not None:
        raise HTTPException(status_code=400, detail="Movie already exists!")

    movie_model = Movie(**new_movie.model_dump())
    db.add(movie_model)
    db.commit()
    db.refresh(movie_model)
    return JSONResponse(
        status_code=201,
        content={
            "movie_id": movie_model.movie_id,
            "title": movie_model.title,
            "director": movie_model.director,
            "genre": movie_model.genre,
            "duration": movie_model.duration,
            "rating": movie_model.rating,
        },
    )


@app.put("/movies/{movie_id}")
def update_movie(movie_id: int, updated_movie: MovieUpdate, db: db_dependency):

    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie Not found!")
    update_data = updated_movie.model_dump(exclude_unset=True,exclude_none=True)
    for key, value in update_data.items():
        setattr(movie, key, value)
    db.commit()
    db.refresh(movie)

    return JSONResponse(
        status_code=200,
        content={
            "movie_id": movie.movie_id,
            "title": movie.title,
            "director": movie.director,
            "genre": movie.genre,
            "duration": movie.duration,
            "rating": movie.rating,
        },
    )


@app.delete("/movies/{movie_id}")
def delete_movie(db: db_dependency, movie_id: int):
    movie = db.query(Movie).filter(Movie.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie Not found!")
    db.query(Movie).filter(Movie.movie_id == movie_id).delete()
    db.commit()
    return JSONResponse(
        status_code=200, content={"message": "Movie deleted successfully"}
    )
