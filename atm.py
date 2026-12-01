"""
Vaultline ATM - a console ATM / bank simulator.
Python Sem 1 capstone: variables, conditionals, loops, functions,
lists/dicts, strings, file handling and exception handling.
"""

import json
import os
from datetime import datetime, date

DATA_FILE = "accounts.json"
DAILY_LIMIT = 20000      # max cash withdrawal per day
MAX_DEPOSIT = 50000      # max amount per deposit
MAX_ATTEMPTS = 3         # wrong PINs before the card locks
NOTES = [2000, 500, 200, 100]


# ---------- data storage (file handling) ----------

def default_accounts():
    """Two demo accounts used the first time the program runs."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    return [
        {"number": "4821", "name": "Riya Khan", "pin": "1234", "balance": 48250,
         "failed": 0, "locked": False, "withdrawn_today": 0, "last_withdraw_date": "",
         "history": [{"time": now, "type": "Deposit", "amount": 48250,
                      "balance": 48250, "note": "Opening deposit"}]},
        {"number": "7730", "name": "Kabir Singh", "pin": "1234", "balance": 12000,
         "failed": 0, "locked": False, "withdrawn_today": 0, "last_withdraw_date": "",
         "history": [{"time": now, "type": "Deposit", "amount": 12000,
                      "balance": 12000, "note": "Opening deposit"}]},
    ]


def save_accounts(accounts):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(accounts, f, indent=2)


def load_accounts():
    """Load accounts from the JSON file, or create it if it does not exist."""
    if not os.path.exists(DATA_FILE):
        accounts = default_accounts()
        save_accounts(accounts)
        return accounts
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        print("Could not read accounts.json, starting with demo data.")
        return default_accounts()


# ---------- helpers ----------

def money(amount):
    return f"Rs. {amount:,}"


def read_amount(prompt):
    """Ask for a whole-number amount above zero. Returns None if invalid."""
    try:
        value = int(input(prompt).strip())
    except ValueError:
        print("Please enter a whole number, for example 500.")
        return None
    if value <= 0:
        print("Amount must be greater than zero.")
        return None
    return value


def add_history(account, kind, amount, note):
    account["history"].append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "type": kind,
        "amount": amount,
        "balance": account["balance"],
        "note": note,
    })


def note_breakdown(amount):
    parts = []
    for note in NOTES:
        count, amount = divmod(amount, note)
        if count:
            parts.append(f"{count} x Rs.{note}")
    return ", ".join(parts)


def print_receipt(account, kind, amount):
    print("\n" + "-" * 28)
    print("      VAULTLINE ATM")
    print("-" * 28)
    print(f"{kind:<10}{money(amount):>18}")
    print(f"Account   {account['number']:>18}")
    print(f"Balance   {money(account['balance']):>18}")
    print(datetime.now().strftime("%d-%m-%Y %H:%M"))
    print("-" * 28 + "\n")


def find_account(accounts, number):
    for account in accounts:
        if account["number"] == number:
            return account
    return None


# ---------- login ----------

def login(accounts):
    """Return the logged-in account, or None."""
    number = input("Account number: ").strip()
    account = find_account(accounts, number)
    if account is None:
        print("Account not found.")
        return None
    if account["locked"]:
        print("This card is locked. Delete accounts.json to reset the demo.")
        return None

    while account["failed"] < MAX_ATTEMPTS:
        pin = input("Enter 4-digit PIN: ").strip()
        if pin == account["pin"]:
            account["failed"] = 0
            save_accounts(accounts)
            print(f"\nWelcome, {account['name']}!")
            return account
        account["failed"] += 1
        left = MAX_ATTEMPTS - account["failed"]
        if left > 0:
            print(f"Wrong PIN. {left} attempt(s) left.")
        save_accounts(accounts)

    account["locked"] = True
    save_accounts(accounts)
    print("Card locked after 3 wrong PINs.")
    return None


# ---------- features ----------

def check_balance(account):
    print(f"\nAvailable balance: {money(account['balance'])}")


def deposit(account):
    amount = read_amount("Amount to deposit: ")
    if amount is None:
        return
    if amount > MAX_DEPOSIT:
        print(f"Deposits are limited to {money(MAX_DEPOSIT)} at a time.")
        return
    account["balance"] += amount
    add_history(account, "Deposit", amount, "Cash deposit")
    print(f"Deposited {money(amount)}.")
    print_receipt(account, "Deposit", amount)


def withdraw(account):
    today = str(date.today())
    if account["last_withdraw_date"] != today:
        account["last_withdraw_date"] = today
        account["withdrawn_today"] = 0
    remaining = DAILY_LIMIT - account["withdrawn_today"]

    print(f"Daily limit left: {money(remaining)}")
    amount = read_amount("Amount to withdraw (multiples of 100): ")
    if amount is None:
        return
    if amount % 100 != 0:
        print("Enter a multiple of 100.")
    elif amount > account["balance"]:
        print(f"Insufficient balance. You have {money(account['balance'])}.")
    elif amount > remaining:
        print(f"Daily limit exceeded. You can withdraw {money(remaining)} today.")
    else:
        account["balance"] -= amount
        account["withdrawn_today"] += amount
        add_history(account, "Withdraw", amount, "ATM cash")
        print(f"Dispensing: {note_breakdown(amount)}")
        print_receipt(account, "Withdraw", amount)


def transfer(accounts, account):
    to_number = input("Transfer to account number: ").strip()
    target = find_account(accounts, to_number)
    if target is None:
        print("Account not found.")
        return
    if target is account:
        print("You cannot transfer to your own account.")
        return
    amount = read_amount("Amount to transfer: ")
    if amount is None:
        return
    if amount > account["balance"]:
        print(f"Insufficient balance. You have {money(account['balance'])}.")
        return
    account["balance"] -= amount
    target["balance"] += amount
    add_history(account, "Transfer out", amount, f"To {target['name']}")
    add_history(target, "Transfer in", amount, f"From {account['name']}")
    print(f"Sent {money(amount)} to {target['name']}.")
    print_receipt(account, "Transfer", amount)


def mini_statement(account):
    print("\nLast 5 transactions")
    print(f"{'Time':<17}{'Type':<13}{'Amount':>12}{'Balance':>12}")
    for t in account["history"][-5:]:
        print(f"{t['time']:<17}{t['type']:<13}{money(t['amount']):>12}{money(t['balance']):>12}")


def change_pin(account):
    old = input("Current PIN: ").strip()
    if old != account["pin"]:
        print("Current PIN is incorrect.")
        return
    new = input("New 4-digit PIN: ").strip()
    if not (new.isdigit() and len(new) == 4):
        print("PIN must be exactly 4 digits.")
        return
    if new != input("Repeat new PIN: ").strip():
        print("The PINs do not match.")
        return
    account["pin"] = new
    print("PIN changed.")


# ---------- main program ----------

def session(accounts, account):
    """Menu loop shown after a successful login."""
    while True:
        print("\n1. Check balance   2. Deposit    3. Withdraw")
        print("4. Transfer        5. Statement  6. Change PIN   7. Log out")
        choice = input("Choose an option: ").strip()

        if choice == "1":
            check_balance(account)
        elif choice == "2":
            deposit(account)
        elif choice == "3":
            withdraw(account)
        elif choice == "4":
            transfer(accounts, account)
        elif choice == "5":
            mini_statement(account)
        elif choice == "6":
            change_pin(account)
        elif choice == "7":
            save_accounts(accounts)
            print("Thank you for banking with Vaultline. Goodbye!")
            return
        else:
            print("Invalid option. Choose 1 to 7.")
        save_accounts(accounts)


def main():
    accounts = load_accounts()
    print("=" * 28)
    print("   VAULTLINE ATM SIMULATOR")
    print("=" * 28)
    print("Demo accounts: 4821 and 7730, PIN 1234")

    while True:
        print("\n1. Insert card   2. Exit")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            account = login(accounts)
            if account:
                session(accounts, account)
        elif choice == "2":
            print("Goodbye!")
            break
        else:
            print("Invalid option.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram stopped.")
