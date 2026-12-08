
import pandas as pd
from sqlalchemy import text

from src.database import get_database_engine
from src.ingestion import load_transactions
from src.validation import validate_transactions


def load_into_database(df: pd.DataFrame) -> int:
    """
    Load valid transaction records into MySQL.

    INSERT IGNORE prevents duplicate transaction IDs
    from being inserted again.
    """

    if df.empty:
        print("No valid transactions available for loading.")
        return 0

    engine = get_database_engine()

    # Select only database table columns
    columns = [
        "transaction_id",
        "customer_id",
        "transaction_date",
        "transaction_type",
        "amount",
        "account_type",
        "channel",
        "balance",
        "status"
    ]

    db_df = df[columns].copy()

    # Prepare date values for MySQL
    db_df["transaction_date"] = pd.to_datetime(
        db_df["transaction_date"],
        errors="raise"
    ).dt.date

    # Prepare records for insertion
    records = db_df.to_dict(orient="records")

    insert_query = text("""
        INSERT IGNORE INTO transactions (
            transaction_id,
            customer_id,
            transaction_date,
            transaction_type,
            amount,
            account_type,
            channel,
            balance,
            status
        )
        VALUES (
            :transaction_id,
            :customer_id,
            :transaction_date,
            :transaction_type,
            :amount,
            :account_type,
            :channel,
            :balance,
            :status
        )
    """)

    # Execute all inserts in one database transaction
    with engine.begin() as connection:
        result = connection.execute(
            insert_query,
            records
        )

    inserted_count = result.rowcount

    print("\nDATABASE LOADING SUMMARY")
    print("------------------------")
    print("Records received:", len(records))
    print("New records inserted:", inserted_count)
    print("Duplicate records skipped:", len(records) - inserted_count)

    return inserted_count


def main():

    # Step 1: Import raw transactions
    raw_df = load_transactions()

    # Step 2: Validate transactions
    valid_df, rejected_df = validate_transactions(raw_df)

    # Step 3: Load only valid records into MySQL
    load_into_database(valid_df)

    print("\nRejected records:", len(rejected_df))


if __name__ == "__main__":
    main()
