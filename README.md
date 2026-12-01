# Vaultline ATM Simulator

A console-based ATM / bank simulator written in Python. No real money is involved, and it uses only the standard library, so there is nothing to install.

## Features

- Account number and 4-digit PIN login
- Card locks after 3 wrong PINs
- Check balance
- Deposit (limit of Rs. 50,000 per deposit)
- Withdraw in multiples of Rs. 100, with a Rs. 20,000 daily limit and a note breakdown
- Transfer money between accounts
- Mini statement (last 5 transactions)
- Change PIN
- Printed receipts
- Data saved to `accounts.json`, so balances persist between runs

## How to run

1. Install [Python 3.8+](https://www.python.org/downloads/).
2. Download or clone this repository.
3. Open a terminal in the project folder and run:

```bash
python atm.py
```

On some systems use `python3 atm.py`.

## Demo accounts

| Account number | Name        | PIN  |
|----------------|-------------|------|
| 4821           | Riya Khan   | 1234 |
| 7730           | Kabir Singh | 1234 |

To reset all data (including locked cards), delete `accounts.json` and run the program again.

## Python concepts used

| Concept | Where |
|---|---|
| Variables and constants | `DAILY_LIMIT`, `MAX_ATTEMPTS`, `NOTES` |
| Conditionals (`if/elif/else`) | Withdrawal rules, menu choices |
| Loops (`while`, `for`) | Main menu, PIN attempts, note breakdown |
| Functions | One function per feature |
| Lists and dictionaries | Accounts are a list of dicts, history is a list of dicts |
| String formatting | Receipts and statement tables (f-strings) |
| File handling | Saving and loading `accounts.json` |
| Exception handling | Invalid numbers, a corrupted data file, Ctrl+C |

## Project structure

```
atm-simulator/
├── atm.py        # the whole program
├── README.md
└── .gitignore
```

## Future improvements

- Hash PINs instead of storing them as plain text
- Add a bank-admin menu to create and delete accounts
- Add unit tests with `pytest`
- Build a GUI version with Tkinter

## License

Free to use for learning.
