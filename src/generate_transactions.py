import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

OUTPUT_PATH = Path("data/transactions.csv")
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

CATEGORIES = ["books", "electronics", "clothing", "sports", "home"]
STATUSES = ["paid", "pending", "cancelled"]
USERS = [f"u{i:03d}" for i in range(1, 101)]

def main():
    random.seed(42)
    rows = []
    start_date = datetime(2026, 5, 1, 8, 0, 0)

    for i in range(1500):
        event_time = start_date + timedelta(
            days=random.randint(0, 30),
            hours=random.randint(0, 12),
            minutes=random.randint(0, 59),
        )
        status = random.choices(STATUSES, weights=[0.72, 0.18, 0.10], k=1)[0]
        category = random.choice(CATEGORIES)

        if category == "electronics":
            amount = random.uniform(150, 1200)
        elif category == "sports":
            amount = random.uniform(50, 700)
        elif category == "home":
            amount = random.uniform(40, 600)
        elif category == "clothing":
            amount = random.uniform(20, 350)
        else:
            amount = random.uniform(10, 250)

        rows.append({
            "transaction_id": i + 1,
            "event_time": event_time.strftime("%Y-%m-%d %H:%M:%S"),
            "user_id": random.choice(USERS),
            "category": category,
            "amount": round(amount, 2),
            "status": status,
        })

    df = pd.DataFrame(rows)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Utworzono plik: {OUTPUT_PATH}")
    print(f"Liczba wierszy: {len(df)}")
    print(df.head(10))

if __name__ == "__main__":
    main()
