"""
QUESTION:
GET /employees aur DELETE /employees/{id}.
Computed field bonus (salary ka 10%).
GET /employees/sorted salary ke descending order me.
POST /employees: name (str), department (str), salary (positive float),
experience_years (non-negative int). Employee pehle se ho to 402.

Run:  uvicorn employees:app --reload
"""
import json
from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field
from offline_setup import setup_offline_docs

app = FastAPI(docs_url=None, redoc_url=None)
setup_offline_docs(app)


# ---------- Validation (naya record kaisa hona chahiye) ----------
class Employee(BaseModel):
    name: str = Field(..., examples=['Neha Rao'])
    department: str = Field(..., examples=['Finance'])
    salary: float = Field(..., gt=0, examples=[50000])
    experience_years: int = Field(..., ge=0, examples=[2])


# ---------- JSON file padhna aur likhna ----------
def load_data():
    with open("employees.json", "r") as f:
        return json.load(f)


def save_data(data):
    with open("employees.json", "w") as f:
        json.dump(data, f, indent=4)


# ---------- (A) Saare records dikhana ----------
@app.get("/employees")
def get_employees():
    return load_data()


# ---------- (A) id se delete karna ----------
@app.delete("/employees/{employee_id}", description="Delete a employee by id")
def delete_employee(employee_id: str = Path(..., description="ID of the employee", example="E001")):
    data = load_data()

    if employee_id not in data:
        raise HTTPException(status_code=404, detail="Employee not found")

    del data[employee_id]
    save_data(data)
    return {"message": "Employee deleted successfully"}


# ---------- (B) salary se sort (bada pehle) ----------
@app.get("/employees/sorted")
def sorted_employees():
    data = load_data()

    # computed field har record me jodo
    for item in data.values():
        item["bonus"] = round(item["salary"] * 0.10, 2)

    return sorted(data.values(), key=lambda x: x["salary"], reverse=True)


# ---------- (C) Naya record add karna ----------
@app.post("/employees")
def add_employee(employee: Employee):
    data = load_data()

    # pehle se hai to 402
    for old in data.values():
        if old["name"].lower() == employee.name.lower():
            raise HTTPException(status_code=402, detail="Employee already exists")

    # khali id dhundho: E001, E002, ...
    number = 1
    while f"E{number:03d}" in data:
        number = number + 1
    new_id = f"E{number:03d}"

    data[new_id] = employee.model_dump()   # object ko dictionary banata hai
    save_data(data)

    print("Employee added successfully")
    return {"message": "Employee added successfully", "id": new_id}
