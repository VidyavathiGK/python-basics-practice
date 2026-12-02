# File: test_bank_extensions.py
from decimal import Decimal
import pytest

from decimal_bank_accounts import DecimalSavingsAccount, InsufficientFundsError
from persistent_bank_ledger import LedgerAccount


def test_decimal_interest_and_min_balance():
    sav = DecimalSavingsAccount("SAV-10", "Kiran Nair", initial_balance=Decimal("200.00"))
    sav.apply_interest()
    assert sav.balance == Decimal("207.00")
    with pytest.raises(InsufficientFundsError):
        sav.withdraw(Decimal("160.00"))


def test_frozen_account_blocks_withdrawal_and_persists_json(tmp_path):
    acct = LedgerAccount("ACC-20", "Maya Lin", balance=500.0)
    acct.freeze("Card lost")
    with pytest.raises(PermissionError):
        acct.withdraw(50.0)

    out_file = tmp_path / "account.json"
    acct.save_json(out_file)

    loaded = LedgerAccount.load_json(out_file)
    assert loaded.account_id == "ACC-20"
    assert loaded.status == "frozen"
    assert loaded.balance == 500.0
    assert len(loaded.entries) == 2
