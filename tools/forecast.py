from langchain_core.tools import tool
from sqlalchemy import text
from tools.db import SessionLocal
from datetime import date, timedelta

@tool
def forecast_sales(months: int = 3) -> list[dict]:
    """
    Делает прогноз продаж на указанное количество месяцев вперед.
    Используй этот инструмент, если пользователь просит спрогнозировать спрос, 
    объем продаж или планирует закупки на будущее.
    
    Аргументы:
    - months: на сколько месяцев вперед делать прогноз (по умолчанию 3).
    """
    db = SessionLocal()
    try:
        query = text("""
            SELECT SUM(quantity) as total_qty 
            FROM sales 
            WHERE sale_date >= :start_date
        """)
        start_date = date.today() - timedelta(days=90)
        result = db.execute(query, {"start_date": start_date}).scalar()
        
        total_qty = result if result else 0
        avg_monthly_qty = total_qty / 3.0
        
        forecast_data = []
        current_date = date.today()
        for i in range(1, months + 1):
            next_month = (current_date.month + i - 1) % 12 + 1
            next_year = current_date.year + (current_date.month + i - 1) // 12
            month_name = f"{next_year}-{next_month:02d}"
            
            forecast_data.append({
                "month": month_name,
                "forecasted_quantity": round(avg_monthly_qty)
            })
            
        return forecast_data
    except Exception as e:
        return [{"error": f"Ошибка при прогнозировании: {str(e)}"}]
    finally:
        db.close()