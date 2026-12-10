import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from finance_classes import (Transaction, FinanceManager, TransactionType,
                             is_valid_date)


class FinanceApp:
    def __init__(self, root, manager=None):
        self.manager = manager or FinanceManager()
        self.root = root
        self.root.title("Учет личных финансов")
        self.root.geometry("800x600")
        self.setup_ui()

    def setup_ui(self):
        #форма ввода
        input_frame = ttk.LabelFrame(self.root, text="Добавить операцию", padding=10)
        input_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, sticky=tk.W)
        self.amount_entry = ttk.Entry(input_frame)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Категория:").grid(row=1, column=0, sticky=tk.W)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var,
                                           state="readonly")
        self.category_combo['values'] = [c.name for c in self.manager.categories]
        self.category_combo.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=2, column=0, sticky=tk.W)
        self.date_entry = ttk.Entry(input_frame)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.date_entry.grid(row=2, column=1, padx=5, pady=2)

        ttk.Label(input_frame, text="Описание:").grid(row=3, column=0, sticky=tk.W)
        self.desc_entry = ttk.Entry(input_frame)
        self.desc_entry.grid(row=3, column=1, padx=5, pady=2)

        #кнопки
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=10)
        ttk.Button(button_frame, text="Добавить операцию",
                   command=self.add_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Удалить выбранную",
                   command=self.delete_transaction).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Аналитика",
                   command=self.show_analytics).pack(side=tk.LEFT, padx=5)

        #баланс
        info_frame = ttk.LabelFrame(self.root, text="Финансовая информация", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        self.balance_label = ttk.Label(info_frame, text="", font=('Arial', 12, 'bold'))
        self.balance_label.pack()
        self.update_balance()

        #таблица
        table_frame = ttk.LabelFrame(self.root, text="История операций", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        columns = ('#1', '#2', '#3', '#4', '#5')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        for col, text, width in (('#1', 'Дата', 100), ('#2', 'Категория', 120),
                                 ('#3', 'Тип', 80), ('#4', 'Сумма', 100),
                                 ('#5', 'Описание', 200)):
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width)
        self.tree.tag_configure('income', foreground='green')
        self.tree.tag_configure('expense', foreground='red')

        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.update_table()

    #действия
    def add_transaction(self):
        try:
            amount = float(self.amount_entry.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму!")
            return
        if amount <= 0:
            messagebox.showwarning("Ошибка", "Сумма должна быть больше нуля!")
            return

        category_name = self.category_var.get()
        date = self.date_entry.get().strip()
        description = self.desc_entry.get()

        if not category_name or not date:
            messagebox.showwarning("Ошибка", "Заполните обязательные поля!")
            return
        if not is_valid_date(date):
            messagebox.showwarning("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД!")
            return
        category = self.manager.find_category(category_name)
        if not category:
            messagebox.showwarning("Ошибка", "Выберите корректную категорию!")
            return

        self.manager.add_transaction(Transaction(amount, category, date, description))
        self.update_table()
        self.update_balance()
        self.clear_inputs()

    def delete_transaction(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Удаление", "Выберите операцию в таблице.")
            return
        index = self.tree.index(selected[0])
        self.manager.delete_transaction(index)
        self.update_table()
        self.update_balance()

    def show_analytics(self):
        summary = self.manager.get_category_summary()
        win = tk.Toplevel(self.root)
        win.title("Аналитика по категориям")
        win.geometry("300x400")
        if not summary:
            ttk.Label(win, text="Операций пока нет.").pack(padx=10, pady=10)
            return
        for category, amount in summary.items():
            color = "green" if amount >= 0 else "red"
            ttk.Label(win, text=f"{category}: {amount:.2f} руб.",
                      foreground=color).pack(padx=10, pady=2, anchor=tk.W)

    #обновление
    def update_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for t in self.manager.transactions:
            tag = 'income' if t.category.type == TransactionType.INCOME else 'expense'
            self.tree.insert('', tk.END, tags=(tag,), values=(
                t.date, t.category.name, t.category.type.value,
                f"{t.amount:.2f}", t.description))

    def update_balance(self):
        balance = self.manager.get_balance()
        color = "green" if balance >= 0 else "red"
        self.balance_label.config(text=f"Текущий баланс: {balance:.2f} руб.",
                                  foreground=color)

    def clear_inputs(self):
        self.amount_entry.delete(0, tk.END)
        self.desc_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))


if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceApp(root)
    root.mainloop()
