# File: persistent_bank_ledger.py
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path


@dataclass(frozen=True)
class TransactionRecord:
    tx_id: str
    kind: str  # "deposit", "withdrawal", "interest", "status"
    amount: float
    balance_after: float
    timestamp: str
    note: str = ""


class LedgerAccount:
    def __init__(self, account_id: str, account_holder: str, balance: float = 0.0):
        self.account_id = account_id
        self.account_holder = account_holder
        self.balance = round(float(balance), 2)
        self.status = "active"  # "active", "frozen", "closed"
        self.entries: list[TransactionRecord] = []
        self._counter = 0
        self._add_entry("status", 0.0, "Account created")

    def _add_entry(self, kind: str, amount: float, note: str = "") -> None:
        self._counter += 1
        record = TransactionRecord(
            tx_id=f"{self.account_id}-TX-{self._counter:04d}",
            kind=kind,
            amount=round(float(amount), 2),
            balance_after=self.balance,
            timestamp=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            note=note,
        )
        self.entries.append(record)

    def freeze(self, reason: str = "Security review") -> None:
        if self.status == "closed":
            raise ValueError("Cannot freeze a closed account.")
        self.status = "frozen"
        self._add_entry("status", 0.0, f"Frozen: {reason}")

    def unfreeze(self) -> None:
        if self.status == "closed":
            raise ValueError("Cannot unfreeze a closed account.")
        self.status = "active"
        self._add_entry("status", 0.0, "Account unfrozen")

    def _require_active(self) -> None:
        if self.status != "active":
            raise PermissionError(f"Account is '{self.status}'; transactions are blocked.")

    def deposit(self, amount: float, note: str = "") -> float:
        self._require_active()
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.balance = round(self.balance + float(amount), 2)
        self._add_entry("deposit", float(amount), note)
        return self.balance

    def withdraw(self, amount: float, note: str = "") -> float:
        self._require_active()
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.balance:
            raise ValueError("Insufficient funds.")
        self.balance = round(self.balance - float(amount), 2)
        self._add_entry("withdrawal", float(amount), note)
        return self.balance

    def to_dict(self) -> dict:
        return {
            "account_id": self.account_id,
            "account_holder": self.account_holder,
            "balance": self.balance,
            "status": self.status,
            "entries": [asdict(entry) for entry in self.entries],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "LedgerAccount":
        acct = cls(
            account_id=data["account_id"],
            account_holder=data["account_holder"],
            balance=data["balance"],
        )
        acct.status = data.get("status", "active")
        acct.entries = [TransactionRecord(**item) for item in data.get("entries", [])]
        acct._counter = len(acct.entries)
        return acct

    def save_json(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")

    @classmethod
    def load_json(cls, path: str | Path) -> "LedgerAccount":
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.from_dict(raw)


if __name__ == "__main__":
    acct = LedgerAccount("ACC-101", "Kiran Nair", balance=300.0)
    acct.deposit(150.0, note="Salary")
    acct.freeze("Unusual travel login")
    print("Status:", acct.status, "| Balance:", acct.balance)
