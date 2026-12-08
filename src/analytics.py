
import pandas as pd
from sqlalchemy import text

from src.database import get_database_engine


def get_daily_summary():
    """Return daily transaction totals."""

    query = text("""
    SELECT
        transaction_date,
        COUNT(*) AS transaction_count,
        SUM(amount) AS total_amount
    FROM transactions
    WHERE status = 'SUCCESS'
    GROUP BY transaction_date
    ORDER BY transaction_date
""")

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def get_customer_history(customer_id):
    """Return transaction history for one customer."""

    query = text("""
        SELECT
            transaction_id,
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            status,
            channel
        FROM transactions
        WHERE customer_id = :customer_id
        ORDER BY transaction_date
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(
            query,
            connection,
            params={"customer_id": customer_id}
        )


def get_channel_summary():
    """Analyze successful transactions by channel."""

    query = text("""
        SELECT
            channel,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY channel
        ORDER BY total_amount DESC
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def get_failed_pending_transactions():
    """Retrieve failed and pending transactions."""

    query = text("""
        SELECT
            transaction_id,
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            status
        FROM transactions
        WHERE status IN ('FAILED', 'PENDING')
        ORDER BY transaction_date
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def get_top_customers(limit=5):
    """Find customers with the highest successful transaction value."""

    if not isinstance(limit, int) or limit < 1:
        raise ValueError("limit must be a positive integer.")

    query = text("""
        SELECT
            customer_id,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_transaction_value
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY customer_id
        ORDER BY total_transaction_value DESC
        LIMIT :limit
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(
            query,
            connection,
            params={"limit": limit}
        )


def get_monthly_summary():
    """Calculate monthly transaction activity."""

    query = text("""
        SELECT
            DATE_FORMAT(transaction_date, '%Y-%m')
                AS transaction_month,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY DATE_FORMAT(transaction_date, '%Y-%m')
        ORDER BY transaction_month
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def get_transaction_type_summary():
    """Calculate successful credit, debit and transfer totals."""

    query = text("""
        SELECT
            transaction_type,
            COUNT(*) AS transaction_count,
            SUM(amount) AS total_amount
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY transaction_type
        ORDER BY transaction_type
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def get_customer_rankings():
    """Rank customers using a SQL window function."""

    query = text("""
        SELECT
            customer_id,
            SUM(amount) AS total_transaction_value,
            RANK() OVER (
                ORDER BY SUM(amount) DESC
            ) AS customer_rank
        FROM transactions
        WHERE status = 'SUCCESS'
        GROUP BY customer_id
    """)

    engine = get_database_engine()

    with engine.connect() as connection:
        return pd.read_sql_query(query, connection)


def run_analytics():

    print("\n1. DAILY TRANSACTION SUMMARY")
    print(get_daily_summary().to_string(index=False))

    print("\n2. CHANNEL-WISE SUMMARY")
    print(get_channel_summary().to_string(index=False))

    print("\n3. FAILED AND PENDING TRANSACTIONS")
    print(get_failed_pending_transactions().to_string(index=False))

    print("\n4. TOP 5 CUSTOMERS")
    print(get_top_customers().to_string(index=False))

    print("\n5. MONTHLY SUMMARY")
    print(get_monthly_summary().to_string(index=False))

    print("\n6. TRANSACTION TYPE SUMMARY")
    print(get_transaction_type_summary().to_string(index=False))

    print("\n7. CUSTOMER RANKINGS")
    print(get_customer_rankings().to_string(index=False))


if __name__ == "__main__":
    run_analytics()
