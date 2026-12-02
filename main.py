import sys
from database import Database  # Імпортуємо Database з файлу database.py

def main():
    db = Database()
    buffer = ""

    for line in sys.stdin:
        buffer += " " + line.strip()
        while ";" in buffer:
            cmd, buffer = buffer.split(";", 1)
            try:
                res = db.execute(cmd)
                if res:
                    print(res)
            except Exception as e:
                print(f"Помилка: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()