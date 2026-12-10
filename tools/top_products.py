from langchain_core.tools import tool
from sqlalchemy import text
from tools.db import SessionLocal

@tool
def get_top_products(limit: int = 5) -> list[dict]:
    """
    Возвращает список самых продаваемых товаров (топ по продажам).
    Используй этот инструмент, если пользователь просит показать топ товаров, 
    самые популярные позиции или лидеров продаж.
    
    Аргументы:
    - limit: количество товаров в топе (по умолчанию 5).
    """
    db = SessionLocal()
    try:
        query = text("""
            SELECT p.name AS product_name, SUM(s.quantity) AS total_sold
            FROM sales s
            JOIN products p ON s.product_id = p.id
            GROUP BY p.id, p.name
            ORDER BY total_sold DESC
            LIMIT :limit
        """)
        
        result = db.execute(query, {"limit": limit}).fetchall()
        
        return [{"product": row.product_name, "sold": float(row.total_sold)} for row in result]
    except Exception as e:
        return [{"error": f"Ошибка при запросе к БД: {str(e)}"}]
    finally:
        db.close()