import sys
import re
from table import Table

class Database:
    def __init__(self):
        self.tables = {}

    def execute(self, command):
        cmd = re.sub(r"//.*", "", command).strip().rstrip(";").strip()
        if not cmd:
            return None

        # create
        match_create = re.match(r"CREATE\s+(\w+)\s*\((.*)\)", cmd, re.I)
        if match_create:
            table_name, cols_str = match_create.groups()
            if table_name in self.tables:
                raise ValueError("Table '{table_name}' already exists")

            cols = []
            for c in cols_str.split(","):
                c = c.strip()
                if not c:
                    continue
                # Відкидаємо необов'язкове слово INDEXED, залишаючи лише назву стовпця
                col_name = re.sub(r"\s+INDEXED$", "", c, flags=re.I).strip()
                if not re.match(r"^[a-zA-Z][a-zA-Z0-9_]*$", col_name):
                    raise ValueError(f"Invalid column name: '{col_name}'")
                cols.append(col_name)

            if not cols:
                raise ValueError("Table must have at least one column")


            self.tables[table_name] = Table(table_name, cols)
            return f"Table {table_name} has been created."

        # Insert
        match_insert = re.match(r"INSERT\s+(?:INTO\s+)?(\w+)\s*\((.*)\)", cmd, re.I)
        if match_insert:
            table_name, vals_str = match_insert.groups()
            if table_name not in self.tables:
                raise ValueError("Table '{table_name}' do not exists")

            vals_str_normalized = vals_str.replace("“", '"').replace("”", '"')
            values = re.findall(r'"([^"]*)"', vals_str_normalized)

            # Перевіряємо, чи немає зайвих аргументів без лапок (за кількістю ком)
            raw_parts = [p.strip() for p in vals_str_normalized.split(",") if p.strip()]
            if len(values) != len(raw_parts):
                raise ValueError("All inserted values must be enclosed in double quotes")

            self.tables[table_name].insert(values)
            return f"1 row has been inserted into {table_name}."

        # SELECT
        match_select = re.match(
            r"^SELECT\s+FROM\s+([a-zA-Z][a-zA-Z0-9_]*)(?:\s+WHERE\s+(.*?))?(?:\s+ORDER_BY\s+(.*?))?$",
            cmd,
            re.I | re.S,
        )
        if match_select:
            table_name, where_clause, order_by_clause = match_select.groups()
            if table_name not in self.tables:
                raise ValueError(f"Table '{table_name}' does not exist")

            # Нормалізуємо лапки у WHERE, якщо користувач скопіював “value” з методички
            if where_clause:
                where_clause = where_clause.replace("“", '"').replace("”", '"')

            # Викликаємо метод select у класі Table (він сам відфільтрує, відсортує і поверне ASCII-таблицю)
            return self.tables[table_name].select(where_clause, order_by_clause)

        raise ValueError("Incorrect or unknown command")

