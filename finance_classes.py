import csv
from datetime import datetime
from enum import Enum


class TransactionType(Enum):
    INCOME = "Доход"
    EXPENSE = "Расход"


class Category:
    def __init__(self, name, type):
        self.name = name
        self.type = type

    def __repr__(self):
        return f"Category({self.name!r}, {self.type.value})"


class Transaction:
    def __init__(self, amount, category, date, description=""):
        self.amount = amount
        self.category = category
        self.date = date
        self.description = description

    def __repr__(self):
        return (f"Transaction({self.amount}, {self.category.name!r}, "
                f"{self.date!r}, {self.description!r})")


class FinanceManager:
    CSV_HEADER = ['Amount', 'Category', 'Type', 'Date', 'Description']

    def __init__(self, filename="transactions.csv"):
        self.filename = filename
        self.transactions = []
        self.categories = [
            Category("Зарплата", TransactionType.INCOME),
            Category("Инвестиции", TransactionType.INCOME),
            Category("Чаевые", TransactionType.INCOME),
            Category("Продукты", TransactionType.EXPENSE),
            Category("Транспорт", TransactionType.EXPENSE),
            Category("Развлечения", TransactionType.EXPENSE),
        ]
        self.load_from_file()

    #операции
    def find_category(self, name):
        return next((c for c in self.categories if c.name == name), None)

    def add_transaction(self, transaction):
        self.transactions.append(transaction)
        self.save_to_file()

    def delete_transaction(self, index):
        if 0 <= index < len(self.transactions):
            del self.transactions[index]
            self.save_to_file()

    #аналитика
    def get_balance(self):
        income = sum(t.amount for t in self.transactions
                     if t.category.type == TransactionType.INCOME)
        expenses = sum(t.amount for t in self.transactions
                       if t.category.type == TransactionType.EXPENSE)
        return income - expenses

    def get_category_summary(self):
        """Сумма по каждой категории: доходы +, расходы −."""
        summary = {}
        for t in self.transactions:
            name = t.category.name
            summary.setdefault(name, 0)
            if t.category.type == TransactionType.INCOME:
                summary[name] += t.amount
            else:
                summary[name] -= t.amount
        return summary

    # ---------- файлы ----------
    def save_to_file(self):
        with open(self.filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(self.CSV_HEADER)
            for t in self.transactions:
                writer.writerow([t.amount, t.category.name,
                                 t.category.type.value, t.date, t.description])

    def load_from_file(self):
        self.transactions = []
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                for row in csv.DictReader(f):
                    category = self.find_category(row['Category'])
                    if category:
                        self.transactions.append(Transaction(
                            amount=float(row['Amount']),
                            category=category,
                            date=row['Date'],
                            description=row['Description'],
                        ))
        except FileNotFoundError:
            pass


def is_valid_date(text):
    """Проверка формата ГГГГ-ММ-ДД."""
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return True
    except ValueError:
        return False
