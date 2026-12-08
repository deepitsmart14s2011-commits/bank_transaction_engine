
import pandas as pd

from src.ingestion import load_transactions
from pathlib import Path

ALLOWED_TRANSACTION_TYPES = {
    "CREDIT",
    "DEBIT",
    "TRANSFER"
}

ALLOWED_ACCOUNT_TYPES = {
    "SAVINGS",
    "CURRENT"
}

ALLOWED_CHANNELS = {
    "ATM",
    "ONLINE",
    "BRANCH",
    "MOBILE"
}

ALLOWED_STATUSES = {
    "SUCCESS",
    "FAILED",
    "PENDING"
}


def validate_transactions(df: pd.DataFrame):
    """
    Validate banking transaction records.

    Returns:
        valid_df: Transactions that pass all validation checks.
        rejected_df: Transactions that fail one or more checks.
    """

    df = df.copy()

    # Store rejection reasons for each record
    df["rejection_reason"] = ""

    # Standardize text fields
    text_columns = [
        "transaction_id",
        "customer_id",
        "transaction_type",
        "account_type",
        "channel",
        "status"
    ]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()

    # Standardize categorical values
    categorical_columns = [
        "transaction_type",
        "account_type",
        "channel",
        "status"
    ]

    for column in categorical_columns:
        df[column] = df[column].str.upper()

    # 1. Required fields
    required_columns = [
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

    for column in required_columns:
        missing = df[column].isna() | (
            df[column].astype("string").str.strip() == ""
        )

        df.loc[missing, "rejection_reason"] += (
            f"Missing {column}; "
        )

    # 2. Duplicate transaction IDs
    duplicate_ids = (
        df["transaction_id"].notna()
        & df["transaction_id"].duplicated(keep="first")
    )

    df.loc[duplicate_ids, "rejection_reason"] += (
        "Duplicate transaction ID; "
    )

    # 3. Transaction type
    invalid_type = ~df["transaction_type"].isin(
        ALLOWED_TRANSACTION_TYPES
    )

    df.loc[invalid_type, "rejection_reason"] += (
        "Invalid transaction type; "
    )

    # 4. Account type
    invalid_account = ~df["account_type"].isin(
        ALLOWED_ACCOUNT_TYPES
    )

    df.loc[invalid_account, "rejection_reason"] += (
        "Invalid account type; "
    )

    # 5. Channel
    invalid_channel = ~df["channel"].isin(
        ALLOWED_CHANNELS
    )

    df.loc[invalid_channel, "rejection_reason"] += (
        "Invalid channel; "
    )

    # 6. Transaction status
    invalid_status = ~df["status"].isin(
        ALLOWED_STATUSES
    )

    df.loc[invalid_status, "rejection_reason"] += (
        "Invalid status; "
    )

    # 7. Transaction date
    original_dates = df["transaction_date"].copy()

    parsed_dates = pd.to_datetime(
        original_dates,
        errors="coerce"
    )

    invalid_date = parsed_dates.isna()

    df.loc[invalid_date, "rejection_reason"] += (
        "Invalid transaction date; "
    )

    df["transaction_date"] = parsed_dates

    # 8. Amount validation
    original_amounts = df["amount"].copy()

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    invalid_amount = (
        df["amount"].isna()
        | (df["amount"] <= 0)
    )

    df.loc[invalid_amount, "rejection_reason"] += (
        "Invalid transaction amount; "
    )

    # 9. Balance validation
    df["balance"] = pd.to_numeric(
        df["balance"],
        errors="coerce"
    )

    invalid_balance = (
        df["balance"].isna()
        | (df["balance"] < 0)
    )

    df.loc[invalid_balance, "rejection_reason"] += (
        "Invalid account balance; "
    )

    # Separate valid and rejected records
    valid_df = df[df["rejection_reason"] == ""].copy()

    rejected_df = df[df["rejection_reason"] != ""].copy()

    return valid_df, rejected_df


def save_validation_results(valid_df, rejected_df):

    project_root = Path(__file__).resolve().parent.parent

    processed_folder = project_root / "data" / "processed"
    rejected_folder = project_root / "data" / "rejected"

    processed_folder.mkdir(parents=True, exist_ok=True)
    rejected_folder.mkdir(parents=True, exist_ok=True)

    valid_path = processed_folder / "cleaned_transactions.csv"
    rejected_path = rejected_folder / "invalid_transactions.csv"

    valid_df.to_csv(valid_path, index=False)
    rejected_df.to_csv(rejected_path, index=False)

    print("\nValidation files saved:")
    print(valid_path)
    print(rejected_path)


if __name__ == "__main__":

    # Import raw transaction data
    transactions = load_transactions()

    # Validate transaction records
    valid_transactions, rejected_transactions = (
        validate_transactions(transactions)
    )

    # Display validation summary
    print("\nVALIDATION SUMMARY")
    print("------------------")

    print("Total imported:", len(transactions))
    print("Valid transactions:", len(valid_transactions))
    print("Rejected transactions:", len(rejected_transactions))
    save_validation_results(
    valid_transactions,
    rejected_transactions
)

    print("\nRejected transaction details:")

    if rejected_transactions.empty:
        print("No rejected transactions.")
    else:
        print(
            rejected_transactions[
                ["transaction_id", "rejection_reason"]
            ]
        )
