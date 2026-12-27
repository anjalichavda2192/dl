"""
QUESTION:
GET /orders aur DELETE /orders/{id} (id na mile to exception).
Computed field total_amount (quantity x unit_price).
GET /orders/sorted descending order me.
POST /orders: customer_name (str), item (str), quantity (positive int), unit_price (positive float).
Update me order id na mile to 404, POST body invalid ho to 400.

Run:  uvicorn orders:app --reload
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
class Order(BaseModel):
    customer_name: str = Field(..., examples=['Rahul Sharma'])
    item: str = Field(..., examples=['Laptop'])
    quantity: int = Field(..., gt=0, examples=[2])
    unit_price: float = Field(..., gt=0, examples=[55000])


# Galat input par 400 (warna FastAPI 422 deta hai)
@app.exception_handler(RequestValidationError)
def invalid_input(request, exc):
    return JSONResponse(status_code=400, content={"detail": "Invalid input"})


# ---------- JSON file padhna aur likhna ----------
def load_data():
    with open("orders.json", "r") as f:
        return json.load(f)


def save_data(data):
    with open("orders.json", "w") as f:
        json.dump(data, f, indent=4)


# ---------- (A) Saare records dikhana ----------
@app.get("/orders")
def get_orders():
    return load_data()


# ---------- (A) id se delete karna ----------
@app.delete("/orders/{order_id}", description="Delete a order by id")
def delete_order(order_id: str = Path(..., description="ID of the order", example="O001")):
    data = load_data()

    if order_id not in data:
        raise HTTPException(status_code=404, detail="Order not found")

    del data[order_id]
    save_data(data)
    return {"message": "Order deleted successfully"}


# ---------- (B) total_amount se sort (bada pehle) ----------
@app.get("/orders/sorted")
def sorted_orders():
    data = load_data()

    # computed field har record me jodo
    for item in data.values():
        item["total_amount"] = item["quantity"] * item["unit_price"]

    return sorted(data.values(), key=lambda x: x["total_amount"], reverse=True)


# ---------- (C) Naya record add karna ----------
@app.post("/orders")
def add_order(order: Order):
    data = load_data()

    # khali id dhundho: O001, O002, ...
    number = 1
    while f"O{number:03d}" in data:
        number = number + 1
    new_id = f"O{number:03d}"

    data[new_id] = order.model_dump()   # object ko dictionary banata hai
    save_data(data)

    print("Order added successfully")
    return {"message": "Order added successfully", "id": new_id}


# ---------- Update: id nahi mili to 404 ----------
@app.put("/orders/{order_id}")
def update_order(order_id: str, order: Order):
    data = load_data()

    if order_id not in data:
        raise HTTPException(status_code=404, detail="Order not found")

    data[order_id] = order.model_dump()
    save_data(data)
    return {"message": "Order updated successfully"}
