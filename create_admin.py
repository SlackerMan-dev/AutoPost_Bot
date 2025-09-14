#!/usr/bin/env python3
"""
Скрипт для создания первого пользователя-администратора
"""

import sys
import os
from sqlalchemy.orm import Session
from database import SessionLocal, User
from auth import get_password_hash

def create_admin_user(username: str, password: str):
    """Создание пользователя-администратора"""
    db = SessionLocal()
    
    try:
        # Проверяем, существует ли пользователь
        existing_user = db.query(User).filter(User.username == username).first()
        if existing_user:
            print(f"❌ Пользователь с именем '{username}' уже существует!")
            return False
        
        # Создаем нового пользователя
        hashed_password = get_password_hash(password)
        admin_user = User(
            username=username,
            hashed_password=hashed_password
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print(f"✅ Пользователь-администратор '{username}' успешно создан!")
        print(f"🆔 ID пользователя: {admin_user.id}")
        print(f"👤 Имя пользователя: {admin_user.username}")
        print(f"📅 Дата создания: {admin_user.created_at}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка создания пользователя: {str(e)}")
        db.rollback()
        return False
    finally:
        db.close()

def main():
    """Основная функция"""
    print("🔐 Создание пользователя-администратора")
    print("=" * 50)
    
    # Получаем данные от пользователя
    if len(sys.argv) == 3:
        username = sys.argv[1]
        password = sys.argv[2]
    else:
        username = input("Введите имя пользователя: ").strip()
        if not username:
            print("❌ Имя пользователя не может быть пустым!")
            return
        
        password = input("Введите пароль: ").strip()
        if not password:
            print("❌ Пароль не может быть пустым!")
            return
    
    # Создаем пользователя
    success = create_admin_user(username, password)
    
    if success:
        print("\n🚀 Теперь вы можете войти в систему:")
        print(f"   Логин: {username}")
        print(f"   Пароль: {password}")
        print("\n📱 Откройте http://localhost:8000 в браузере")
        print("   или используйте API: POST /auth/login")
    else:
        print("\n❌ Не удалось создать пользователя")
        sys.exit(1)

if __name__ == "__main__":
    main()
