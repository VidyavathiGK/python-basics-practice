# File: decimal_bank_accounts.py
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


class InsufficientFundsError(Exception):
    """Raised when a transaction violates balance or overdraft rules."""


def to_money(value: int | float | str | Decimal) -> Decimal:
    """Convert numeric input safely into a 2-decimal-place Decimal."""
    if isinstance(value, bool):
        raise TypeError("Amount cannot be a boolean.")
    try:
        dec = value if isinstance(value, Decimal) else Decimal(str(value))
    except InvalidOperation as exc:
        raise TypeError("Amount must be a valid number.") from exc
    if not dec.is_finite():
        raise ValueError("Amount must be finite.")
    return dec.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class AbstractAccount(ABC):
    def __init__(self, account_id: str, account_holder: str, initial_balance: Decimal = Decimal("0.00")):
        if not account_id or not account_id.strip():
            raise ValueError("Account ID cannot be empty.")
        if not account_holder or not account_holder.strip():
            raise ValueError("Account holder name cannot be empty.")

        opening = to_money(initial_balance)
        if opening < Decimal("0.00"):
            raise ValueError("Initial balance cannot be negative.")

        self.account_id = account_id.strip()
        self.account_holder = account_holder.strip()
        self._balance = opening
        self._transactions: list[str] = []
        self._record(f"Opened {type(self).__name__} with balance ${self._balance:.2f}")

    @property
    def balance(self) -> Decimal:
        return self._balance

    def _record(self, message: str) -> None:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self._transactions.append(f"[{timestamp}] {message}")

    def _positive_amount(self, amount: int | float | str | Decimal) -> Decimal:
        money = to_money(amount)
        if money <= Decimal("0.00"):
            raise ValueError("Amount must be greater than zero.")
        return money

    def deposit(self, amount: int | float | str | Decimal) -> Decimal:
        money = self._positive_amount(amount)
        self._balance = to_money(self._balance + money)
        self._record(f"Deposited ${money:.2f} | Balance: ${self._balance:.2f}")
        return self._balance

    @abstractmethod
    def withdraw(self, amount: int | float | str | Decimal) -> Decimal:
        """Subclasses must define how withdrawals and limits are enforced."""

    def statement(self) -> list[str]:
        return list(self._transactions)


class DecimalSavingsAccount(AbstractAccount):
    def __init__(
        self,
        account_id: str,
        account_holder: str,
        initial_balance: Decimal = Decimal("50.00"),
        interest_rate: Decimal = Decimal("0.035"),
        min_balance: Decimal = Decimal("50.00"),
    ):
        floor = to_money(min_balance)
        start = to_money(initial_balance)
        if start < floor:
            raise ValueError(f"Initial balance must be at least ${floor:.2f}.")
        super().__init__(account_id, account_holder, start)
        self.interest_rate = Decimal(str(interest_rate))
        self.min_balance = floor

    def withdraw(self, amount: int | float | str | Decimal) -> Decimal:
        money = self._positive_amount(amount)
        projected = to_money(self._balance - money)
        if projected < self.min_balance:
            raise InsufficientFundsError(
                f"Withdrawal would breach minimum balance of ${self.min_balance:.2f}."
            )
        self._balance = projected
        self._record(f"Withdrew ${money:.2f} | Balance: ${self._balance:.2f}")
        return self._balance

    def apply_interest(self) -> Decimal:
        interest = to_money(self._balance * self.interest_rate)
        self._balance = to_money(self._balance + interest)
        self._record(f"Applied interest +${interest:.2f} | Balance: ${self._balance:.2f}")
        return self._balance
