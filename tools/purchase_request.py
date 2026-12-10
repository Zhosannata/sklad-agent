from langchain_core.tools import tool
from sqlalchemy import text
from tools.db import SessionLocal

@tool
def generate_purchase_request(product_name: str, desired_stock: int = 100) -> dict:
    """
    Генерирует заявку на закупку товара. 
    Используй этот инструмент, если пользователь просит сформировать заявку на пополнение склада,
    заказать товар у поставщика или узнать, сколько нужно докупить.
    
    Аргументы:
    - product_name: точное название товара (например, "Цемент М500").
    - desired_stock: желаемое количество на складе после поставки (по умолчанию 100).
    """
    db = SessionLocal()
    try:
        # 1. Достаем ВСЕ товары из базы (их всего 10, это быстро)
        query = text("SELECT id, name, stock_quantity FROM products")
        rows = db.execute(query).fetchall()
        
        # 2. Ищем нужный товар прямо в Python (без учета регистра)
        found_product = None
        search_term = product_name.lower().strip()
        
        for row in rows:
            if search_term in row.name.lower():
                found_product = row
                break
                
        # 3. Если не нашли - возвращаем ошибку
        if not found_product:
            return {"error": f"Товар '{product_name}' не найден в номенклатуре."}
            
        pid, found_name, current_stock = found_product
        
        # 4. Считаем, сколько нужно докупить
        if current_stock >= desired_stock:
            return {
                "status": "ok",
                "message": f"Товара '{found_name}' достаточно на складе ({current_stock} шт.). Закупка не требуется."
            }
            
        needed = desired_stock - current_stock
        
        # 5. Возвращаем успешный результат
        return {
            "status": "created",
            "product": found_name,
            "current_stock": current_stock,
            "desired_stock": desired_stock,
            "quantity_to_order": needed,
            "message": f"Сформирована заявка на закупку {needed} шт. товара '{found_name}'."
        }
    except Exception as e:
        return {"error": f"Ошибка при создании заявки: {str(e)}"}
    finally:
        db.close()