import random
import string
import time
from database import Database


def random_string(length=8):
    return "".join(random.choices(string.ascii_letters, k=length))


def populate_table(db, table_name, num_rows):
    """Заповнює таблицю тестовими даними."""
    db.execute(f"CREATE {table_name} (id INDEXED, name INDEXED, favourite_food);")
    foods = ["Sausages", "Fish", "Milk", "Meat", "Sour cream", "Cheese", "Chicken"]

    for i in range(num_rows):
        row_id = f"{i:06d}"  # Форматуємо з нулями спереду для коректного рядкового порівняння
        name = random_string(8)
        food = random.choice(foods)
        db.execute(f'INSERT INTO {table_name} ("{row_id}", "{name}", "{food}");')


def measure_select(db, query, operations_count):
    """Вимірює сумарний та середній час виконання operations_count запитів SELECT."""
    # Прогріваємо один раз, щоб виключити вплив кешування регулярних виразів
    db.execute(query)

    start_time = time.perf_counter()
    for _ in range(operations_count):
        db.execute(query)
    end_time = time.perf_counter()

    total_time = end_time - start_time
    avg_time_ms = (total_time / operations_count) * 1000
    ops_per_sec = operations_count / total_time if total_time > 0 else float("inf")
    return total_time, avg_time_ms, ops_per_sec


def run_benchmarks():
    random.seed(42)  # Фіксуємо seed для відтворюваності результатів

    # Перевіряємо на таблицях розміром 1 000 та 10 000 рядків
    table_sizes = [1_000, 10_000]
    # Виконуємо 1 000 та 10 000 операцій SELECT
    op_counts = [1_000, 10_000]

    for rows_count in table_sizes:
        print("=" * 75)
        print(f"ТЕСТУВАННЯ НА ТАБЛИЦІ РОЗМІРОМ: {rows_count} РЯДКІВ")
        print("=" * 75)

        db = Database()
        table_name = f"cats_{rows_count}"

        t0 = time.perf_counter()
        populate_table(db, table_name, rows_count)
        t_insert = time.perf_counter() - t0
        print(f"Час генерації та вставки {rows_count} рядків: {t_insert:.4f} сек\n")

        queries = [
            ("1. Простий SELECT (усі рядки)", f"SELECT FROM {table_name};"),
            ("2. SELECT + WHERE (фільтрація)", f'SELECT FROM {table_name} WHERE name > "M";'),
            ("3. SELECT + ORDER_BY (сортування)", f"SELECT FROM {table_name} ORDER_BY name ASC, id DESC;"),
            ("4. SELECT + WHERE + ORDER_BY", f'SELECT FROM {table_name} WHERE name > "M" ORDER_BY favourite_food DESC;'),
        ]

        for ops in op_counts:
            print(f"--- Кількість операцій SELECT: {ops} ---")
            print(f"{'Тип запиту':<36} | {'Загальний час':<14} | {'Середній час':<14} | {'Операцій/сек'}")
            print("-" * 85)

            for label, sql in queries:
                total_s, avg_ms, ops_sec = measure_select(db, sql, ops)
                print(f"{label:<36} | {total_s:>10.4f} сек | {avg_ms:>10.4f} мс | {ops_sec:>10.1f}")
            print()


if __name__ == "__main__":
    run_benchmarks()