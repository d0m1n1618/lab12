from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

DATA_PATH = Path("data/transactions.csv")
DATABASE_URL = "postgresql+psycopg2://bi:bi@127.0.0.1:5433/ntpd"

def main():
    if not DATA_PATH.exists():
        raise FileNotFoundError("Najpierw uruchom: python src/generate_transactions.py")

    df = pd.read_csv(DATA_PATH)
    df["event_time"] = pd.to_datetime(df["event_time"])

    engine = create_engine(DATABASE_URL)

    with engine.begin() as conn:
        df.to_sql("transactions", conn, if_exists="replace", index=False)
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_transactions_event_time ON transactions(event_time);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_transactions_category ON transactions(category);"))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status);"))

    print("Zaladowano dane do PostgreSQL.")
    print("Tabela: transactions")
    print(f"Liczba wierszy: {len(df)}")

if __name__ == "__main__":
    main()
