from app.order_service import get_orders

def generate_report(user_id):
    orders = get_orders(user_id)

    total = 0
    lines = []

    for o in orders:
        total += o["price"]

        lines.append(
            f"PRODUCT={o['product']} PRICE={o['price']}"
        )

    report = "\n".join(lines)

    report += f"\nTOTAL={total}"

    print(report)

    return report
