import re
class Table:
    def __init__(self, name, columns):
        self.name = name
        self.columns = columns  # Список назв колонок
        self.rows = []          # Список записів (списків значень)

    def insert(self, values):
        if len(values) != len(self.columns):
            raise ValueError(f"Очікувалося {len(self.columns)} значень, отримано {len(values)}")
        self.rows.append(values)

    def select(self, where_clause=None, order_by_clause=None):
        result_rows = list(self.rows)

        # 1. Обробка WHERE
        if where_clause:
            match_where = re.match(r'^\s*(\w+)\s*>\s*(?:"([^"]*)"|(\w+))\s*$', where_clause)
            if not match_where:
                raise ValueError(f"Некоректний синтаксис умови WHERE: '{where_clause}'")

            col1, const_val, col2 = match_where.groups()

            if col1 not in self.columns:
                raise ValueError(f"Невідомий стовпець '{col1}' у WHERE")

            col1_idx = self.columns.index(col1)

            filtered = []
            for row in result_rows:
                val1 = row[col1_idx]
                if const_val is not None:
                    # Порівняння з константною "value"
                    if val1 > const_val:
                        filtered.append(row)
                elif col2 is not None:
                    # Порівняння зі значенням іншої колонки
                    if col2 not in self.columns:
                        raise ValueError(f"Невідомий стовпець '{col2}' у WHERE")
                    col2_idx = self.columns.index(col2)
                    if val1 > row[col2_idx]:
                        filtered.append(row)

            result_rows = filtered

        # 2. Обробка ORDER_BY
        if order_by_clause:
            items = [item.strip() for item in order_by_clause.split(",") if item.strip()]
            sort_rules = []

            for item in items:
                parts = item.split()
                col = parts[0]
                direction = "ASC"
                if len(parts) > 1:
                    direction = parts[1].upper()

                if col not in self.columns:
                    raise ValueError(f"Невідомий стовпець '{col}' у ORDER_BY")

                if direction not in ("ASC", "DESC"):
                    raise ValueError(f"Некоректний напрямок сортування '{direction}'")

                col_idx = self.columns.index(col)
                sort_rules.append((col_idx, direction == "DESC"))

            # Сортування здійснюється від найменш пріоритетного до найважливішого критерію
            for col_idx, is_desc in reversed(sort_rules):
                result_rows.sort(key=lambda r: r[col_idx], reverse=is_desc)

        return self.format_ascii_table(result_rows)

    def format_ascii_table(self, rows):
        """Побудова красивої ASCII-таблиці"""
        if not self.columns:
            return ""

        # Розрахунок максимальної ширини колонок
        col_widths = [len(col) for col in self.columns]
        for row in rows:
            for idx, val in enumerate(row):
                col_widths[idx] = max(col_widths[idx], len(str(val)))

        border = "+" + "+".join("-" * (w + 2) for w in col_widths) + "+"
        header = "|" + "|".join(f" {self.columns[i].center(col_widths[i])} " for i in range(len(self.columns))) + "|"

        lines = [border, header, border]
        for row in rows:
            row_line = "|" + "|".join(f" {str(row[i]).ljust(col_widths[i])} " for i in range(len(row))) + "|"
            lines.append(row_line)

        lines.append(border)
        return "\n".join(lines)