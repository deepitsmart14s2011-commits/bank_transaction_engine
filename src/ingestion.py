
from pathlib import Path
import re

import pandas as pd


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Default location of the raw transaction CSV
DEFAULT_CSV_PATH = (
    PROJECT_ROOT / "data" / "raw" / "bank_transactions.csv"
)

# Required columns for this project
REQUIRED_COLUMNS = {
    "transaction_id",
    "customer_id",
    "transaction_date",
    "transaction_type",
    "amount",
    "account_type",
    "channel",
    "balance",
    "status",
}


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert column names into lowercase snake_case.

    Example:
        Transaction_ID -> transaction_id
        Customer ID    -> customer_id
    """

    df = df.copy()

    normalized_names = []

    for column in df.columns:
        name = str(column).strip().lower()
        name = re.sub(r"[^a-z0-9]+", "_", name)
        name = name.strip("_")
        normalized_names.append(name)

    # Reject duplicate names created during normalization
    if len(normalized_names) != len(set(normalized_names)):
        raise ValueError(
            "Duplicate column names found after normalization."
        )

    df.columns = normalized_names

    return df


def load_transactions(
    file_path: str | Path = DEFAULT_CSV_PATH
) -> pd.DataFrame:
    """
    Import transaction records from a CSV file.

    Returns:
        pandas.DataFrame: Imported transaction records.
    """

    csv_path = Path(file_path)

    # 1. Check whether the file exists
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Transaction file not found: {csv_path}"
        )

    # 2. Check whether the file is empty
    if csv_path.stat().st_size == 0:
        raise ValueError("Transaction CSV file is empty.")

    # 3. Read CSV using Pandas
    try:
        df = pd.read_csv(
            csv_path,
            encoding="utf-8-sig",
            low_memory=False
        )
    except pd.errors.EmptyDataError as error:
        raise ValueError(
            "Transaction CSV contains no readable data."
        ) from error
    except pd.errors.ParserError as error:
        raise ValueError(
            "Unable to parse the transaction CSV file."
        ) from error

    # 4. Normalize column names
    df = normalize_column_names(df)

    # 5. Check required columns
    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    # 6. Display import summary
    print("Transaction data imported successfully.")
    print(f"File: {csv_path.name}")
    print(f"Total rows imported: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    return df


if __name__ == "__main__":
    transactions = load_transactions()

    print("\nFirst five transaction records:")
    print(transactions.head())

    print("\nColumn names:")
    print(transactions.columns.tolist())
