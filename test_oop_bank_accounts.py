# File: test_oop_bank_accounts.py
import pytest

from oop_bank_accounts import BankAccount, CheckingAccount, InsufficientFundsError, SavingsAccount
from oop_bank_system import BankSystem


def test_deposit_and_withdraw_updates_balance():
    acct = BankAccount("ACC-1", "Asha Rao", initial_balance=200)
    assert acct.deposit(50) == 250
    assert acct.withdraw(120) == 130
    assert len(acct.statement()) == 3


@pytest.mark.parametrize("bad_amount", [0, -10, -0.01])
def test_non_positive_amount_raises(bad_amount):
    acct = BankAccount("ACC-1", "Asha Rao", initial_balance=100)
    with pytest.raises(ValueError):
        acct.deposit(bad_amount)


def test_savings_enforces_minimum_balance():
    sav = SavingsAccount("SAV-1", "Asha Rao", initial_balance=200, min_balance=50)
    with pytest.raises(InsufficientFundsError):
        sav.withdraw(160)
    assert sav.withdraw(100) == 100


def test_checking_allows_overdraft_within_limit():
    chk = CheckingAccount("CHK-1", "Asha Rao", initial_balance=100, overdraft_limit=150)
    assert chk.withdraw(200) == -100
    with pytest.raises(InsufficientFundsError):
        chk.withdraw(100)


def test_transfer_rolls_back_if_deposit_fails(monkeypatch):
    bank = BankSystem()
    a = BankAccount("A", "Alice", initial_balance=500)
    b = BankAccount("B", "Bob", initial_balance=100)
    bank.open_account(a)
    bank.open_account(b)

    def broken_deposit(_amount):
        raise RuntimeError("Simulated ledger failure")

    monkeypatch.setattr(b, "deposit", broken_deposit)

    with pytest.raises(RuntimeError):
        bank.transfer("A", "B", 150)

    assert a.balance == 500
    assert b.balance == 100
