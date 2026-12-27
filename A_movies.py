"""
QUESTION:
GET /movies aur DELETE /movies/{id} (description aur example ke saath).
Computed field popularity_score (rating x 10).
GET /movies/sorted ascending order me.
POST /movies: title (str), director (str), rating (float 0-10), duration_minutes (positive int).
Movie pehle se ho to 409.

Run:  uvicorn movies:app --reload
"""
import json
from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field
from offline_setup import setup_offline_docs

app = FastAPI(docs_url=None, redoc_url=None)
setup_offline_docs(app)


# ---------- Validation (naya record kaisa hona chahiye) ----------
class Movie(BaseModel):
    title: str = Field(..., examples=['Sholay'])
    director: str = Field(..., examples=['Ramesh Sippy'])
    rating: float = Field(..., ge=0, le=10, examples=[8.1])
    duration_minutes: int = Field(..., gt=0, examples=[204])


# ---------- JSON file padhna aur likhna ----------
def load_data():
    with open("movies.json", "r") as f:
        return json.load(f)


def save_data(data):
    with open("movies.json", "w") as f:
        json.dump(data, f, indent=4)


# ---------- (A) Saare records dikhana ----------
@app.get("/movies")
def get_movies():
    return load_data()


# ---------- (A) id se delete karna ----------
@app.delete("/movies/{movie_id}", description="Delete a movie by id")
def delete_movie(movie_id: str = Path(..., description="ID of the movie", example="M001")):
    data = load_data()

    if movie_id not in data:
        raise HTTPException(status_code=404, detail="Movie not found")

    del data[movie_id]
    save_data(data)
    return {"message": "Movie deleted successfully"}


# ---------- (B) popularity_score se sort (chhota pehle) ----------
@app.get("/movies/sorted")
def sorted_movies():
    data = load_data()

    # computed field har record me jodo
    for item in data.values():
        item["popularity_score"] = round(item["rating"] * 10, 2)

    return sorted(data.values(), key=lambda x: x["popularity_score"])


# ---------- (C) Naya record add karna ----------
@app.post("/movies")
def add_movie(movie: Movie):
    data = load_data()

    # pehle se hai to 409
    for old in data.values():
        if old["title"].lower() == movie.title.lower():
            raise HTTPException(status_code=409, detail="Movie already exists")

    # khali id dhundho: M001, M002, ...
    number = 1
    while f"M{number:03d}" in data:
        number = number + 1
    new_id = f"M{number:03d}"

    data[new_id] = movie.model_dump()   # object ko dictionary banata hai
    save_data(data)

    print("Movie added successfully")
    return {"message": "Movie added successfully", "id": new_id}
