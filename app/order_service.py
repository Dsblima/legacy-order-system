from sqlalchemy import text

from app.database import engine

def create_order(data):
    conn = engine.connect()

    query = f"""
    INSERT INTO orders(user_id, product, price)
    VALUES ({data['user_id']}, '{data['product']}', {data['price']})
    """

    conn.execute(text(query))
    conn.commit()

    return {
        "status": "ok"
    }

def get_orders(user_id):
    conn = engine.connect()

    query = f"SELECT * FROM orders WHERE user_id = {user_id}"

    result = conn.execute(text(query))

    items = []

    for row in result:
        items.append({
            "id": row[0],
            "product": row[2],
            "price": row[3]
        })

    return items

def calculate_discount(price, user_type):
    if user_type == "normal":
        return price * 0.95
    elif user_type == "premium":
        return price * 0.8
    elif user_type == "employee":
        return price * 0.5
    elif user_type == "vip":
        return price * 0.7
    else:
        return price
