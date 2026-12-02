
from dataclasses import dataclass
import datetime
from typing import List


@dataclass
class Transaction:
    transaction_id: str
    amount: float
    country: str
    is_international: bool
    customer_id: str
    transaction_type: str
    timestamp: datetime.datetime


def calculate_statistics(transactions):
    """
    Calculates statistics for a list of transactions.
    """

    total_amount = sum(t.amount for t in transactions)
    average_amount = total_amount / len(transactions) if transactions else 0
    max_amount = max(t.amount for t in transactions) if transactions else 0    
    international_count = sum(1 for t in transactions if t.is_international)
    total_transactions_volume = len(transactions)

    return {
        "total_amount": total_amount,
        "average_amount": average_amount,
        "max_amount": max_amount,
        "total_transactions_volume": total_transactions_volume,
        "international_count": international_count,
    }

def calculate_risk_score(transaction: Transaction) -> float:
    """
    Calculates a risk score for a transaction based on its attributes.
    """

    risk_score = 0.0

    if transaction.amount > 5_000:
        risk_score += 0.10

    if transaction.amount > 10_000:
        risk_score += 0.40

    if transaction.is_international:
        risk_score += 0.30

    if transaction.transaction_type == "WITHDRAWAL":
        risk_score += 0.30

    return risk_score

def evaluate_transaction(transaction: Transaction) -> bool:
    """
    Returns True when a transaction requires further investigation.
    """

    if transaction.amount > 10_000:
        return True

    if transaction.is_international and transaction.amount > 5_000:
        return True

    return False


def process_transactions(
    transactions: List[Transaction]
) -> List[str]:

    suspicious_transactions = []

    for transaction in transactions:
        if evaluate_transaction(transaction):
            suspicious_transactions.append(
                transaction.transaction_id
            )

    return suspicious_transactions


transactions = [
    Transaction("TX001", 150.00, "BR", False, "CUST001", "DEPOSIT", datetime.datetime.now()),
    Transaction("TX002", 15000.00, "BR", False, "CUST002", "WITHDRAWAL", datetime.datetime.now()),
    Transaction("TX003", 6000.00, "US", True, "CUST003", "TRANSFER", datetime.datetime.now()),
    Transaction("TX004", 800.00, "BR", False, "CUST004", "DEPOSIT", datetime.datetime.now()),
]

results = process_transactions(transactions)

print("Suspicious transactions:", results)
print("Transaction statistics:", calculate_statistics(transactions))
