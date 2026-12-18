
import pandas as pd
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)

cities = [
    "Chennai", "Bangalore", "Mumbai", "Delhi",
    "Hyderabad", "Coimbatore", "Pune", "Kolkata"
]

couriers = [
    "BlueDart", "Delhivery", "DTDC",
    "Ecom Express", "XpressBees"
]

reasons = [
    "Heavy rainfall affected transportation",
    "High traffic caused delivery disruption",
    "Warehouse processing delay",
    "Package sorting delay",
    "Vehicle breakdown during transit",
    "Unexpected operational backlog",
    "Flight cancellation affected shipment",
    "Address verification required"
]

today = date.today()
orders = []

for i in range(1, 151):

    order_date = today - timedelta(days=random.randint(10, 60))

    promised_date = order_date + timedelta(
        days=random.randint(3, 7)
    )

    status = random.choice([
        "early", "ontime", "late", "late",
        "late", "pending"
    ])

    if status == "early":
        delivered_date = promised_date - timedelta(days=1)

    elif status == "ontime":
        delivered_date = promised_date

    elif status == "late":
        delivered_date = promised_date + timedelta(
            days=random.randint(1, 7)
        )

    else:
        delivered_date = None

    orders.append({
        "order_id": f"ORD{i:04d}",
        "city": random.choice(cities),
        "courier": random.choice(couriers),
        "order_date": order_date,
        "promised_date": promised_date,
        "delivered_date": delivered_date,
        "delay_reason": random.choice(reasons)
    })

df = pd.DataFrame(orders)

Path("data").mkdir(exist_ok=True)

df.to_csv("data/orders.csv", index=False)

print("Dataset generated successfully!")
print(f"Total orders: {len(df)}")
print("Saved to data/orders.csv")
