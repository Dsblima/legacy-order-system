from app.database import SessionLocal
from app.models import User
from app.utils import hash_password

def create_user(name, password):
    db = SessionLocal()

    user = User(
        name=name,
        password=password
    )

    db.add(user)
    db.commit()

    print("user created", name, password)

    return {
        "message": "created"
    }

def login(name, password):
    db = SessionLocal()

    users = db.query(User).all()

    for u in users:
        if u.name == name and u.password == password:
            return {
                "token": hash_password(name + password)
            }

    return None
