
import pandas as pd
import pytest

from src.validation import validate_transactions


# --------------------------------------------------
# 1. SAMPLE VALID TRANSACTION
# --------------------------------------------------

def create_valid_transaction():

    return {
        "transaction_id": "TXN2001",
        "customer_id": "CUST001",
        "transaction_date": "2026-12-01",
        "transaction_type": "CREDIT",
        "amount": 10000,
        "account_type": "SAVINGS",
        "channel": "ONLINE",
        "balance": 50000,
        "status": "SUCCESS"
    }


# --------------------------------------------------
# 2. PYTEST FIXTURE
# --------------------------------------------------

@pytest.fixture
def valid_dataframe():

    transaction = create_valid_transaction()

    return pd.DataFrame([transaction])


# --------------------------------------------------
# 3. TEST VALID TRANSACTION
# --------------------------------------------------

def test_valid_transaction_accepted(valid_dataframe):

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 1
    assert len(rejected_df) == 0


# --------------------------------------------------
# 4. TEST DUPLICATE TRANSACTION ID
# --------------------------------------------------

def test_duplicate_transaction_rejected():

    transaction1 = create_valid_transaction()
    transaction2 = create_valid_transaction()

    transaction2["amount"] = 15000

    df = pd.DataFrame([
        transaction1,
        transaction2
    ])

    valid_df, rejected_df = validate_transactions(df)

    assert len(valid_df) == 1
    assert len(rejected_df) == 1


# --------------------------------------------------
# 5. TEST NEGATIVE AMOUNT
# --------------------------------------------------

def test_negative_amount_rejected(valid_dataframe):

    valid_dataframe.loc[0, "amount"] = -500

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 6. TEST ZERO AMOUNT
# --------------------------------------------------

def test_zero_amount_rejected(valid_dataframe):

    valid_dataframe.loc[0, "amount"] = 0

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 7. TEST INVALID TRANSACTION TYPE
# --------------------------------------------------

def test_invalid_transaction_type_rejected(valid_dataframe):

    valid_dataframe.loc[0, "transaction_type"] = "UNKNOWN"

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 8. TEST MISSING CUSTOMER ID
# --------------------------------------------------

def test_missing_customer_id_rejected(valid_dataframe):

    valid_dataframe.loc[0, "customer_id"] = None

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 9. TEST INVALID TRANSACTION DATE
# --------------------------------------------------

def test_invalid_transaction_date_rejected(valid_dataframe):

    valid_dataframe.loc[0, "transaction_date"] = "INVALID_DATE"

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 10. TEST NEGATIVE BALANCE
# --------------------------------------------------

def test_negative_balance_rejected(valid_dataframe):

    valid_dataframe.loc[0, "balance"] = -1000

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 11. TEST INVALID CHANNEL
# --------------------------------------------------

def test_invalid_channel_rejected(valid_dataframe):

    valid_dataframe.loc[0, "channel"] = "UNKNOWN"

    valid_df, rejected_df = validate_transactions(
        valid_dataframe
    )

    assert len(valid_df) == 0
    assert len(rejected_df) == 1


# --------------------------------------------------
# 12. TEST MULTIPLE INVALID RECORDS
# --------------------------------------------------

def test_multiple_invalid_transactions():

    valid = create_valid_transaction()

    invalid1 = create_valid_transaction()
    invalid1["transaction_id"] = "TXN2002"
    invalid1["amount"] = -500

    invalid2 = create_valid_transaction()
    invalid2["transaction_id"] = "TXN2003"
    invalid2["transaction_type"] = "UNKNOWN"

    df = pd.DataFrame([
        valid,
        invalid1,
        invalid2
    ])

    valid_df, rejected_df = validate_transactions(df)

    assert len(valid_df) == 1
    assert len(rejected_df) == 2


# --------------------------------------------------
# 13. TEST ALL RECORDS INVALID
# --------------------------------------------------

def test_all_transactions_invalid():

    transaction = create_valid_transaction()
    transaction["amount"] = -100

    df = pd.DataFrame([transaction])

    valid_df, rejected_df = validate_transactions(df)

    assert len(valid_df) == 0
    assert len(rejected_df) == 1
