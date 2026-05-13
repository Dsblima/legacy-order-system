from fastapi import FastAPI

from app.user_service import create_user, login
from app.order_service import create_order, get_orders
from app.legacy_report import generate_report
from app.models import Base
from app.database import engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.post("/users")
def create_user_route(data: dict):
    return create_user(
        data["name"],
        data["password"]
    )

@app.post("/login")
def login_route(data: dict):
    return login(
        data["name"],
        data["password"]
    )

@app.post("/orders")
def create_order_route(data: dict):
    return create_order(data)

@app.get("/orders/{user_id}")
def get_orders_route(user_id: int):
    return get_orders(user_id)

@app.get("/report/{user_id}")
def report_route(user_id: int):
    return {
        "report": generate_report(user_id)
    }
