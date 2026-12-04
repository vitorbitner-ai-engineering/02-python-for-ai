import datetime
import decimal

from src.main.transaction_processor import (
    Transaction,
    calculate_risk_score,
    calculate_statistics,
    process_transactions,
)


def make_transaction(
    transaction_id: str,
    amount: decimal.Decimal,
    is_international: bool = False,
) -> Transaction:
    return Transaction(
        transaction_id=transaction_id,
        amount=amount,
        country="US" if is_international else "BR",
        is_international=is_international,
        customer_id="CUST001",
        transaction_type="TRANSFER",
        timestamp=datetime.datetime(2025, 1, 1),
    )


def test_calculate_statistics_returns_aggregates_for_transactions():
    transactions = [
        make_transaction("TX001", decimal.Decimal("100")),
        make_transaction("TX002", decimal.Decimal("250"), is_international=True),
        make_transaction("TX003", decimal.Decimal("150"), is_international=True),
    ]

    assert calculate_statistics(transactions) == {
        "total_volume": decimal.Decimal("500"),
        "average_amount": decimal.Decimal("166.6666666666666666666666667"),
        "max_amount": decimal.Decimal("250"),
        "total_transactions": 3,
        "international_count": 2,
    }


def test_calculate_statistics_returns_zero_values_for_no_transactions():
    assert calculate_statistics([]) == {
        "total_volume": 0,
        "average_amount": 0,
        "max_amount": 0,
        "total_transactions": 0,
        "international_count": 0,
    }


def test_calculate_statistics_handles_single_transaction():
    transaction = make_transaction(
        "TX001",
        decimal.Decimal("75.50"),
        is_international=True,
    )

    assert calculate_statistics([transaction]) == {
        "total_volume": decimal.Decimal("75.50"),
        "average_amount": decimal.Decimal("75.50"),
        "max_amount": decimal.Decimal("75.50"),
        "total_transactions": 1,
        "international_count": 1,
    }


def test_process_transactions_returns_suspicious_transaction_ids_in_order():
    transactions = [
        make_transaction("TX001", decimal.Decimal("150")),
        make_transaction("TX002", decimal.Decimal("10001")),
        make_transaction("TX003", decimal.Decimal("5001"), is_international=True),
        make_transaction("TX004", decimal.Decimal("800")),
    ]

    assert process_transactions(transactions) == ["TX002", "TX003"]


def test_process_transactions_does_not_flag_transactions_at_thresholds():
    transactions = [
        make_transaction("TX001", decimal.Decimal("10000")),
        make_transaction("TX002", decimal.Decimal("5000"), is_international=True),
    ]

    assert process_transactions(transactions) == []

def test_process_transactions_does_not_flag_transactions_at_configurable_thresholds():
    transactions = [
        make_transaction("TX001", decimal.Decimal("10000")),
        make_transaction("TX002", decimal.Decimal("5000"), is_international=True),
    ]

    assert process_transactions(transactions, threshold=decimal.Decimal("0.50")) == []


def test_process_transactions_flags_transaction_meeting_multiple_risk_conditions_once():
    transaction = make_transaction("TX001", decimal.Decimal("12000"), is_international=True)

    assert process_transactions([transaction]) == ["TX001"]


def test_process_transactions_returns_empty_list_for_no_transactions():
    assert process_transactions([]) == []


def test_process_transactions_low_risk():
    transactions = [
        make_transaction("TX001", decimal.Decimal("10"))        
    ]

    assert process_transactions(transactions) == []

def test_process_transactions_high_risk():
    transactions = [
        make_transaction("TX001", decimal.Decimal("12000"))
    ]

    assert process_transactions(transactions) == ["TX001"]

def test_withdrawal_adds_twenty_percent_risk():
    transaction = make_transaction("TX001", decimal.Decimal("100"))

    transaction.transaction_type = "WITHDRAWAL"

    assert calculate_risk_score(transaction) == decimal.Decimal("0.20")

def test_normal_transaction():
    transaction = make_transaction("TX001", decimal.Decimal("100"))    

    assert calculate_risk_score(transaction) == decimal.Decimal("0.00")

def test_high_amount_transaction():
    transaction = make_transaction("TX001", decimal.Decimal("6000"))    

    assert calculate_risk_score(transaction) == decimal.Decimal("0.10")

def test_international_transaction():
    transaction = make_transaction("TX001", decimal.Decimal("100"), is_international=True)    

    assert calculate_risk_score(transaction) == decimal.Decimal("0.30")

def test_withdrawal_transaction():
    transaction = make_transaction("TX001", decimal.Decimal("100"))    
    transaction.transaction_type = "WITHDRAWAL"
    assert calculate_risk_score(transaction) == decimal.Decimal("0.20")

def test_very_high_amount_transaction():
    transaction = make_transaction("TX001", decimal.Decimal("12000"))    

    assert calculate_risk_score(transaction) == decimal.Decimal("0.50")   

def test_all_conditions_transaction():
    transaction = make_transaction("TX001", decimal.Decimal("12000"), is_international=True)
    transaction.transaction_type = "WITHDRAWAL"

    assert calculate_risk_score(transaction) == decimal.Decimal("1.00")   