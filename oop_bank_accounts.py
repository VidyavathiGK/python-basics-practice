# File: oop_bank_accounts.py
from datetime import datetime


class InsufficientFundsError(Exception):
    """Raised when a transaction violates balance or overdraft rules."""


class BankAccount:
    def __init__(self, account_id: str, account_holder: str, initial_balance: float = 0.0):
        if not account_id or not account_id.strip():
            raise ValueError("Account ID cannot be empty.")
        if not account_holder or not account_holder.strip():
            raise ValueError("Account holder name cannot be empty.")
        if initial_balance < 0:
            raise ValueError("Initial balance cannot be negative.")

        self.account_id = account_id.strip()
        self.account_holder = account_holder.strip()
        self._balance = float(initial_balance)
        self._transactions: list[str] = []
        self._record(f"Opened {type(self).__name__} with balance ${self._balance:.2f}")

    @property
    def balance(self) -> float:
        return self._balance

    def _record(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._transactions.append(f"[{timestamp}] {message}")

    def _validate_amount(self, amount: float) -> float:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise TypeError("Amount must be a number.")
        amount = float(amount)
        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        return amount

    def deposit(self, amount: float) -> float:
        amount = self._validate_amount(amount)
        self._balance += amount
        self._record(f"Deposited ${amount:.2f} | Balance: ${self._balance:.2f}")
        return self._balance

    def withdraw(self, amount: float) -> float:
        amount = self._validate_amount(amount)
        if amount > self._balance:
            raise InsufficientFundsError(
                f"Cannot withdraw ${amount:.2f}; balance is ${self._balance:.2f}."
            )
        self._balance -= amount
        self._record(f"Withdrew ${amount:.2f} | Balance: ${self._balance:.2f}")
        return self._balance

    def statement(self) -> list[str]:
        return list(self._transactions)


class SavingsAccount(BankAccount):
    def __init__(
        self,
        account_id: str,
        account_holder: str,
        initial_balance: float = 0.0,
        interest_rate: float = 0.03,
        min_balance: float = 50.0,
    ):
        if initial_balance < min_balance:
            raise ValueError(f"Initial balance must be at least ${min_balance:.2f}.")
        super().__init__(account_id, account_holder, initial_balance)
        self.interest_rate = float(interest_rate)
        self.min_balance = float(min_balance)

    def withdraw(self, amount: float) -> float:
        validated = self._validate_amount(amount)
        if self._balance - validated < self.min_balance:
            raise InsufficientFundsError(
                f"Withdrawal would breach minimum balance of ${self.min_balance:.2f}."
            )
        return super().withdraw(validated)

    def apply_interest(self) -> float:
        interest = self._balance * self.interest_rate
        self._balance += interest
        self._record(f"Applied interest +${interest:.2f} | Balance: ${self._balance:.2f}")
        return self._balance


class CheckingAccount(BankAccount):
    def __init__(
        self,
        account_id: str,
        account_holder: str,
        initial_balance: float = 0.0,
        overdraft_limit: float = 200.0,
    ):
        if overdraft_limit < 0:
            raise ValueError("Overdraft limit cannot be negative.")
        super().__init__(account_id, account_holder, initial_balance)
        self.overdraft_limit = float(overdraft_limit)

    def withdraw(self, amount: float) -> float:
        validated = self._validate_amount(amount)
        max_available = self._balance + self.overdraft_limit
        if validated > max_available:
            raise InsufficientFundsError(
                f"Exceeds available funds plus overdraft (${max_available:.2f})."
            )
        self._balance -= validated
        self._record(f"Withdrew ${validated:.2f} | Balance: ${self._balance:.2f}")
        return self._balance
