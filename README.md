# ksit2026it452-3
lab3 donchenko
## Функциональность

- Учет доходов и расходов
- Категоризация операций
- Расчет текущего баланса
- Аналитика по категориям
- Автосохранение в CSV-файл

## Запуск

1. Установите Python 3.7+
2. Запустите: `python finance_gui.py`
3. Добавляйте операции через форму вверху
4. Просматривайте аналитику через кнопку "Аналитика"

## Структура

- `finance_classes.py` — классы `TransactionType`, `Category`, `Transaction`, `FinanceManager`
- `finance_gui.py` — интерфейс на Tkinter
- `transactions.csv` — хранилище данных
