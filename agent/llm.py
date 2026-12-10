import os
from dotenv import load_dotenv
from langchain_gigachat.chat_models import GigaChat

load_dotenv()

def get_llm():
    credentials = os.getenv("GIGACHAT_API_KEY")
    
    if not credentials or credentials == "ваш_ключ":
        raise ValueError("Не задан GIGACHAT_API_KEY в файле .env")

    llm = GigaChat(
        credentials=credentials,
        scope="GIGACHAT_API_PERS",  # Важно: версия API для физлиц
        verify_ssl_certs=False,     # Отключаем проверку SSL для Windows
        model="GigaChat",
        temperature=0,
        max_retries=3,
    )
    return llm