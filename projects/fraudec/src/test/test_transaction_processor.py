import datetime

from src.main.transaction_processor import Transaction, process_transactions


def make_transaction(
    transaction_id: str,
    amount: float,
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


def test_process_transactions_returns_suspicious_transaction_ids_in_order():
    transactions = [
        make_transaction("TX001", 150),
        make_transaction("TX002", 10_001),
        make_transaction("TX003", 5_001, is_international=True),
        make_transaction("TX004", 800),
    ]

    assert process_transactions(transactions) == ["TX002", "TX003"]


def test_process_transactions_does_not_flag_transactions_at_thresholds():
    transactions = [
        make_transaction("TX001", 10_000),
        make_transaction("TX002", 5_000, is_international=True),
    ]

    assert process_transactions(transactions) == []


def test_process_transactions_flags_transaction_meeting_multiple_risk_conditions_once():
    transaction = make_transaction("TX001", 12_000, is_international=True)

    assert process_transactions([transaction]) == ["TX001"]


def test_process_transactions_returns_empty_list_for_no_transactions():
    assert process_transactions([]) == []


def test_process_transactions_low_risk():
    transactions = [
        make_transaction("TX001", 10)        
    ]

    assert process_transactions(transactions) == []

def test_process_transactions_high_risk():
    transactions = [
        make_transaction("TX001", 12_000)
    ]

    assert process_transactions(transactions) == ["TX001"]
