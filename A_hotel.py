"""
QUESTION:
GET /hotels aur DELETE /hotels/{id} (id na mile to exception).
Computed field price_per_night_with_tax (price x 1.18).
GET /hotels/sorted rating ke descending order me.
POST /hotels: hotel_name (str), city (str), price (positive float), rating (float 0-5).
Same city me same naam ka hotel ho to 409.

Run:  uvicorn hotels:app --reload
"""
import json
from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field
from offline_setup import setup_offline_docs

app = FastAPI(docs_url=None, redoc_url=None)
setup_offline_docs(app)


# ---------- Validation (naya record kaisa hona chahiye) ----------
class Hotel(BaseModel):
    hotel_name: str = Field(..., examples=['Grand Inn'])
    city: str = Field(..., examples=['Surat'])
    price: float = Field(..., gt=0, examples=[5000])
    rating: float = Field(..., ge=0, le=5, examples=[4.5])


# ---------- JSON file padhna aur likhna ----------
def load_data():
    with open("hotels.json", "r") as f:
        return json.load(f)


def save_data(data):
    with open("hotels.json", "w") as f:
        json.dump(data, f, indent=4)


# ---------- (A) Saare records dikhana ----------
@app.get("/hotels")
def get_hotels():
    return load_data()


# ---------- (A) id se delete karna ----------
@app.delete("/hotels/{hotel_id}", description="Delete a hotel by id")
def delete_hotel(hotel_id: str = Path(..., description="ID of the hotel", example="H001")):
    data = load_data()

    if hotel_id not in data:
        raise HTTPException(status_code=404, detail="Hotel not found")

    del data[hotel_id]
    save_data(data)
    return {"message": "Hotel deleted successfully"}


# ---------- (B) rating se sort (bada pehle) ----------
@app.get("/hotels/sorted")
def sorted_hotels():
    data = load_data()

    # computed field har record me jodo
    for item in data.values():
        item["price_per_night_with_tax"] = round(item["price"] * 1.18, 2)

    return sorted(data.values(), key=lambda x: x["rating"], reverse=True)


# ---------- (C) Naya record add karna ----------
@app.post("/hotels")
def add_hotel(hotel: Hotel):
    data = load_data()

    # pehle se hai to 409
    for old in data.values():
        if old["hotel_name"].lower() == hotel.hotel_name.lower() and old["city"].lower() == hotel.city.lower():
            raise HTTPException(status_code=409, detail="Hotel already exists in this city")

    # khali id dhundho: H001, H002, ...
    number = 1
    while f"H{number:03d}" in data:
        number = number + 1
    new_id = f"H{number:03d}"

    data[new_id] = hotel.model_dump()   # object ko dictionary banata hai
    save_data(data)

    print("Hotel added successfully")
    return {"message": "Hotel added successfully", "id": new_id}
