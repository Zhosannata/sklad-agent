import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.db import engine, SessionLocal
from sqlalchemy import text

def init_db():
    print("Инициализация базы данных...")
    
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name VARCHAR(255) NOT NULL,
                category VARCHAR(100),
                stock_quantity INTEGER DEFAULT 0
            );
        """))
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity INTEGER NOT NULL,
                sale_date DATE NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
        """))
    
    db = SessionLocal()
    try:
        res = db.execute(text("SELECT COUNT(*) FROM products")).scalar()
        if res > 0:
            print("База данных уже содержит данные. Пропускаем наполнение.")
            return

        products = [
            ("Цемент М500", "Стройматериалы", 150),
            ("Кирпич красный", "Стройматериалы", 2000),
            ("Песок речной", "Сыпучие", 50),
            ("Гипсокартон", "Отделка", 120),
            ("Утеплитель", "Изоляция", 80),
            ("Плитка керамическая", "Отделка", 300),
            ("Краска белая", "Отделка", 45),
            ("Штукатурка", "Смеси", 60),
            ("Пеноблок", "Стройматериалы", 400),
            ("Линолеум", "Напольные покрытия", 25),
        ]
        for name, cat, stock in products:
            db.execute(
                text("INSERT INTO products (name, category, stock_quantity) VALUES (:n, :c, :s)"), 
                {"n": name, "c": cat, "s": stock}
            )
        db.commit()

        import random
        from datetime import date, timedelta
        for _ in range(500):
            pid = random.randint(1, 10)
            qty = random.randint(1, 50)
            d = date.today() - timedelta(days=random.randint(0, 90))
            db.execute(
                text("INSERT INTO sales (product_id, quantity, sale_date) VALUES (:p, :q, :d)"), 
                {"p": pid, "q": qty, "d": d}
            )
        db.commit()
        print("База данных успешно создана и наполнена!")
    except Exception as e:
        print(f"Ошибка при наполнении БД: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()