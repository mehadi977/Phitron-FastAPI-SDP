from fastapi import FastAPI, HTTPException, status, Query, Body, Path
import json

app = FastAPI()
with open("books.json", "r") as f:
    books = json.load(f)


@app.get("/")
def home():
    return f"This is main Page!..."


@app.get("/books")
def get_books():
    return books

@app.post("/create_books")
def create_book(book: dict = Body(...)):
    books.append(book)
    return "Book added successfully!"


@app.get("/books/sort")
def view_sort_books(
    sort_by: str = Query("rating", description="sort by: rating or pages:"),
    order: str = Query("desc", description="order by: asc or desc:"),
):
    if sort_by not in ["rating", "pages"]:
        raise HTTPException(
            status_code=400, detail="Invalid feild plese in select rating or pages"
        )




        
    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400, detail="Invalid order please chose asc or desc:"
        )
    sorted_data = list(books)
    sorted_data.sort(key=lambda x: x[sort_by], reverse=(order == "desc"))
    return sorted_data


@app.get("/books/{book_id}")
def view_book_by_id(
    book_id: int = Path(..., description="Book id of a book", example="1")
):
    for book in books:
        if book["book_id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book Not found!")

