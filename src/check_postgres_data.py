import pandas as pd
from sqlalchemy import create_engine

DATABASE_URL = "postgresql+psycopg2://bi:bi@127.0.0.1:5433/ntpd"

def main():
    engine = create_engine(DATABASE_URL)

    queries = {
        "Liczba rekordow": "SELECT COUNT(*) AS rows_count FROM transactions;",
        "Przychod paid": "SELECT ROUND(SUM(amount)::numeric, 2) AS paid_revenue FROM transactions WHERE status = 'paid';",
        "Sprzedaz wedlug kategorii": """
            SELECT category,
                   COUNT(*) AS events_count,
                   ROUND(SUM(amount)::numeric, 2) AS total_amount
            FROM transactions
            WHERE status = 'paid'
            GROUP BY category
            ORDER BY total_amount DESC;
        """
    }

    for title, sql in queries.items():
        print(f"\n=== {title} ===")
        print(pd.read_sql(sql, engine))

if __name__ == "__main__":
    main()
