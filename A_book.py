"""
QUESTION:
GET /books aur DELETE by id. Computed field discount (price ka 10%).
GET /books/sorted discount ke descending order me.
POST /books: title (str), author (str), price (positive float), available (bool).
Invalid ho to 400.

Run:  uvicorn books:app --reload
"""
import json
from fastapi import FastAPI, HTTPException, Path
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from offline_setup import setup_offline_docs

app = FastAPI(docs_url=None, redoc_url=None)
setup_offline_docs(app)


# ---------- Validation (naya record kaisa hona chahiye) ----------
class Book(BaseModel):
    title: str = Field(..., examples=['Clean Code'])
    author: str = Field(..., examples=['Robert C. Martin'])
    price: float = Field(..., gt=0, examples=[500])
    available: bool = Field(..., examples=[True])


# Galat input par 400 (warna FastAPI 422 deta hai)
@app.exception_handler(RequestValidationError)
def invalid_input(request, exc):
    return JSONResponse(status_code=400, content={"detail": "Invalid input"})


# ---------- JSON file padhna aur likhna ----------
def load_data():
    with open("books.json", "r") as f:
        return json.load(f)


def save_data(data):
    with open("books.json", "w") as f:
        json.dump(data, f, indent=4)


# ---------- (A) Saare records dikhana ----------
@app.get("/books")
def get_books():
    return load_data()


# ---------- (A) id se delete karna ----------
@app.delete("/books/{book_id}", description="Delete a book by id")
def delete_book(book_id: str = Path(..., description="ID of the book", example="B001")):
    data = load_data()

    if book_id not in data:
        raise HTTPException(status_code=404, detail="Book not found")

    del data[book_id]
    save_data(data)
    return {"message": "Book deleted successfully"}


# ---------- (B) discount se sort (bada pehle) ----------
@app.get("/books/sorted")
def sorted_books():
    data = load_data()

    # computed field har record me jodo
    for item in data.values():
        item["discount"] = round(item["price"] * 0.10, 2)

    return sorted(data.values(), key=lambda x: x["discount"], reverse=True)


# ---------- (C) Naya record add karna ----------
@app.post("/books")
def add_book(book: Book):
    data = load_data()

    # pehle se hai to 400
    for old in data.values():
        if old["title"].lower() == book.title.lower():
            raise HTTPException(status_code=400, detail="Book already exists")

    # khali id dhundho: B001, B002, ...
    number = 1
    while f"B{number:03d}" in data:
        number = number + 1
    new_id = f"B{number:03d}"

    data[new_id] = book.model_dump()   # object ko dictionary banata hai
    save_data(data)

    print("Book added successfully")
    return {"message": "Book added successfully", "id": new_id}
