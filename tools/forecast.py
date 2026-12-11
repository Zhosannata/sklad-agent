from langchain_core.tools import tool
from sqlalchemy import text
from tools.db import SessionLocal
from datetime import date, timedelta

@tool
def forecast_sales(months: int = 3, limit: int = 3) -> list[dict]:
    """
    Делает прогноз продаж на указанное количество месяцев вперед для топ-N товаров.
    Используй этот инструмент, если пользователь просит спрогнозировать спрос, 
    объем продаж или планирует закупки на будущее.
    
    Аргументы:
    - months: на сколько месяцев вперед делать прогноз (по умолчанию 3).
    - limit: сколько топ-товаров прогнозировать (по умолчанию 3).
    """
    db = SessionLocal()
    try:
        # 1. Находим топ-N товаров по продажам за последние 3 месяца
        top_query = text("""
            SELECT p.id, p.name, SUM(s.quantity) as total_qty 
            FROM sales s
            JOIN products p ON s.product_id = p.id
            WHERE s.sale_date >= :start_date
            GROUP BY p.id, p.name
            ORDER BY total_qty DESC
            LIMIT :limit
        """)
        start_date = date.today() - timedelta(days=90)
        top_products = db.execute(top_query, {"start_date": start_date, "limit": limit}).fetchall()
        
        if not top_products:
            return [{"error": "Нет данных о продажах за последние 3 месяца."}]

        forecast_data = []
        
        # 2. Для каждого товара считаем среднемесячные продажи и строим прогноз
        for prod in top_products:
            avg_monthly_qty = prod.total_qty / 3.0
            
            current_date = date.today()
            for i in range(1, months + 1):
                next_month = (current_date.month + i - 1) % 12 + 1
                next_year = current_date.year + (current_date.month + i - 1) // 12
                month_name = f"{next_year}-{next_month:02d}"
                
                forecast_data.append({
                    "product": prod.name,
                    "month": month_name,
                    "forecasted_quantity": round(avg_monthly_qty)
                })
                
        return forecast_data
    except Exception as e:
        return [{"error": f"Ошибка при прогнозировании: {str(e)}"}]
    finally:
        db.close()