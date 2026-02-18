import time
import uuid
from typing import Dict, List, Optional


class InsufficientBalanceError(Exception):
    pass


class TransactionNotFoundError(Exception):
    pass


class InvalidTransactionError(Exception):
    pass


class Wallet:
    def __init__(self, owner: str):
        self.owner = owner
        self.balance = 0.0
        self.transactions: Dict[str, Dict] = {}
        self.transaction_order: List[str] = []
        self.daily_limit = 10000.0
        self.daily_spent = 0.0
        self.last_reset = time.time()

    def _generate_txn_id(self) -> str:
        return str(uuid.uuid4())

    def _reset_daily_limit_if_needed(self):
        current = time.time()
        if current - self.last_reset > 86400:
            self.daily_spent = 0.0
            self.last_reset = current

    def deposit(self, amount: float) -> str:
        if amount <= 0:
            raise InvalidTransactionError("Deposit must be positive")

        txn_id = self._generate_txn_id()

        self.balance += amount

        self.transactions[txn_id] = {
            "type": "deposit",
            "amount": amount,
            "timestamp": time.time(),
            "status": "completed",
        }

        self.transaction_order.append(txn_id)

        return txn_id

    def withdraw(self, amount: float) -> str:
        self._reset_daily_limit_if_needed()

        if amount <= 0:
            raise InvalidTransactionError("Withdrawal must be positive")

        if amount > self.balance:
            raise InsufficientBalanceError("Not enough balance")

        if self.daily_spent + amount > self.daily_limit:
            raise InvalidTransactionError("Daily limit exceeded")

        txn_id = self._generate_txn_id()

        self.balance -= amount
        self.daily_spent += amount

        self.transactions[txn_id] = {
            "type": "withdraw",
            "amount": amount,
            "timestamp": time.time(),
            "status": "completed",
        }

        self.transaction_order.append(txn_id)

        return txn_id

    def transfer(self, amount: float, recipient_wallet: "Wallet") -> str:
        if recipient_wallet == self:
            raise InvalidTransactionError("Cannot transfer to self")

        withdraw_txn = self.withdraw(amount)

        deposit_txn = recipient_wallet.deposit(amount)

        txn_id = self._generate_txn_id()

        self.transactions[txn_id] = {
            "type": "transfer",
            "amount": amount,
            "to": recipient_wallet.owner,
            "withdraw_txn": withdraw_txn,
            "deposit_txn": deposit_txn,
            "timestamp": time.time(),
            "status": "completed",
        }

        self.transaction_order.append(txn_id)

        return txn_id

    def get_transaction(self, txn_id: str) -> Dict:
        if txn_id not in self.transactions:
            raise TransactionNotFoundError()

        return self.transactions[txn_id]

    def get_last_n_transactions(self, n: int) -> List[Dict]:
        if n <= 0:
            return []

        ids = self.transaction_order[-n:]

        return [self.transactions[i] for i in ids]

    def reverse_transaction(self, txn_id: str):
        if txn_id not in self.transactions:
            raise TransactionNotFoundError()

        txn = self.transactions[txn_id]

        if txn["status"] != "completed":
            raise InvalidTransactionError("Cannot reverse")

        if txn["type"] == "deposit":
            if self.balance < txn["amount"]:
                raise InsufficientBalanceError()

            self.balance -= txn["amount"]

        elif txn["type"] == "withdraw":
            self.balance += txn["amount"]

        elif txn["type"] == "transfer":
            # reverse transfer
            self.balance += txn["amount"]

        txn["status"] = "reversed"

    def get_balance(self) -> float:
        return self.balance

    def get_transaction_count(self) -> int:
        return len(self.transactions)
