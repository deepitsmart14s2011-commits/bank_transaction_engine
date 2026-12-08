
import pandas as pd

from src.ingestion import load_transactions
from src.validation import validate_transactions, save_validation_results


def categorize_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Categorize transactions into CREDIT, DEBIT and TRANSFER.
    """

    df = df.copy()

    df["transaction_category"] = df["transaction_type"].map({
        "CREDIT": "Money In",
        "DEBIT": "Money Out",
        "TRANSFER": "Fund Transfer"
    })

    return df


def calculate_transaction_summary(df: pd.DataFrame) -> dict:
    """
    Calculate overall transaction statistics.

    Only SUCCESS transactions are included in monetary totals.
    """

    successful = df[df["status"] == "SUCCESS"].copy()

    summary = {
        "total_records": len(df),
        "successful_transactions": len(successful),
        "total_transaction_value": successful["amount"].sum(),
        "total_credit": successful.loc[
            successful["transaction_type"] == "CREDIT", "amount"
        ].sum(),
        "total_debit": successful.loc[
            successful["transaction_type"] == "DEBIT", "amount"
        ].sum(),
        "total_transfer": successful.loc[
            successful["transaction_type"] == "TRANSFER", "amount"
        ].sum()
    }

    return summary


def status_wise_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Count transactions by status.
    """

    return (
        df.groupby("status")
        .agg(
            transaction_count=("transaction_id", "count"),
            transaction_value=("amount", "sum")
        )
        .reset_index()
    )


def channel_wise_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Analyze transaction activity by channel.
    """

    return (
        df.groupby("channel")
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum")
        )
        .reset_index()
    )


def customer_wise_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Summarize transaction activity for each customer.
    """

    return (
        df.groupby("customer_id")
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum"),
            total_credit=(
                "amount",
                lambda x: x[
                    df.loc[x.index, "transaction_type"] == "CREDIT"
                ].sum()
            ),
            total_debit=(
                "amount",
                lambda x: x[
                    df.loc[x.index, "transaction_type"] == "DEBIT"
                ].sum()
            )
        )
        .reset_index()
    )


def daily_transaction_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate daily transaction activity.
    """

    return (
        df.groupby(df["transaction_date"].dt.date)
        .agg(
            transaction_count=("transaction_id", "count"),
            total_amount=("amount", "sum")
        )
        .reset_index()
        .rename(columns={"transaction_date": "transaction_day"})
    )


def process_transactions(df: pd.DataFrame) -> dict:
    """
    Run the transaction processing workflow.
    """

    categorized_df = categorize_transactions(df)

    successful_df = categorized_df[
        categorized_df["status"] == "SUCCESS"
    ].copy()

    summary = calculate_transaction_summary(categorized_df)

    status_summary = status_wise_summary(categorized_df)

    channel_summary = channel_wise_summary(successful_df)

    customer_summary = customer_wise_summary(successful_df)

    daily_summary = daily_transaction_summary(successful_df)

    return {
        "transactions": categorized_df,
        "summary": summary,
        "status_summary": status_summary,
        "channel_summary": channel_summary,
        "customer_summary": customer_summary,
        "daily_summary": daily_summary
    }


if __name__ == "__main__":

    # Step 1: Import raw transactions
    raw_df = load_transactions()

    # Step 2: Validate transactions
    valid_df, rejected_df = validate_transactions(raw_df)

    # Step 3: Save validation results
    save_validation_results(valid_df, rejected_df)

    # Step 4: Process valid transactions
    results = process_transactions(valid_df)

    print("\nBANKING TRANSACTION SUMMARY")
    print("---------------------------")

    for key, value in results["summary"].items():
        print(f"{key}: {value:,.2f}" if isinstance(value, (int, float))
              else f"{key}: {value}")

    print("\nSTATUS-WISE SUMMARY")
    print(results["status_summary"])

    print("\nCHANNEL-WISE SUCCESSFUL TRANSACTIONS")
    print(results["channel_summary"])

    print("\nCUSTOMER-WISE SUCCESSFUL TRANSACTIONS")
    print(results["customer_summary"])

    print("\nDAILY SUCCESSFUL TRANSACTIONS")
    print(results["daily_summary"])
