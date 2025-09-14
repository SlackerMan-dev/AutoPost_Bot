#!/usr/bin/env python3
"""
Скрипт для запуска Telegram Bot Management Service
"""

import uvicorn
import os
from config import HOST, PORT

if __name__ == "__main__":
    # Проверяем наличие необходимых переменных окружения
    if not os.getenv("TELEGRAM_BOT_TOKEN"):
        print("⚠️  ВНИМАНИЕ: TELEGRAM_BOT_TOKEN не установлен!")
        print("   Создайте файл .env и добавьте TELEGRAM_BOT_TOKEN=your_bot_token")
        print("   Или установите переменную окружения")
        print()
    
    if not os.getenv("SECRET_KEY"):
        print("⚠️  ВНИМАНИЕ: SECRET_KEY не установлен!")
        print("   Создайте файл .env и добавьте SECRET_KEY=your_secret_key")
        print("   Или установите переменную окружения")
        print()
    
    print("🚀 Запуск Telegram Bot Management Service...")
    print(f"📡 Сервер будет доступен по адресу: http://{HOST}:{PORT}")
    print(f"📚 API документация: http://{HOST}:{PORT}/docs")
    print(f"🌐 Веб-интерфейс: http://{HOST}:{PORT}")
    print()
    
    uvicorn.run(
        "main:app",
        host=HOST,
        port=PORT,
        reload=True,
        log_level="info"
    )


