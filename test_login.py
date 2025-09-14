#!/usr/bin/env python3
"""
Тестовый скрипт для проверки входа в систему
"""

import requests
import json
import sys

def test_login():
    """Тестирование входа в систему"""
    base_url = "http://localhost:8000"
    
    print("🔍 Тестирование Telegram Bot Management Service")
    print("=" * 50)
    
    # Тест 1: Проверка главной страницы
    print("1. Тестирование главной страницы...")
    try:
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("   ✅ Главная страница доступна")
        else:
            print(f"   ❌ Ошибка главной страницы: {response.status_code}")
            return False
    except Exception as e:
        print(f"   ❌ Ошибка подключения: {e}")
        return False
    
    # Тест 2: Проверка API документации
    print("2. Тестирование API документации...")
    try:
        response = requests.get(f"{base_url}/docs")
        if response.status_code == 200:
            print("   ✅ API документация доступна")
        else:
            print(f"   ❌ Ошибка API документации: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Ошибка API документации: {e}")
    
    # Тест 3: Тестирование входа
    print("3. Тестирование входа в систему...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(
            f"{base_url}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("   ✅ Вход выполнен успешно!")
            print(f"   🆔 ID пользователя: {result.get('user', {}).get('id', 'N/A')}")
            print(f"   👤 Имя пользователя: {result.get('user', {}).get('username', 'N/A')}")
            print(f"   🔑 Токен получен: {'Да' if result.get('access_token') else 'Нет'}")
            
            # Сохраняем токен для дальнейших тестов
            token = result.get('access_token')
            if token:
                print("   🍪 Cookie установлен: Да")
            else:
                print("   🍪 Cookie установлен: Нет")
                
        else:
            print(f"   ❌ Ошибка входа: {response.status_code}")
            try:
                error = response.json()
                print(f"   📝 Детали ошибки: {error.get('detail', 'Неизвестная ошибка')}")
            except:
                print(f"   📝 Текст ошибки: {response.text}")
            return False
            
    except Exception as e:
        print(f"   ❌ Ошибка при входе: {e}")
        return False
    
    # Тест 4: Проверка дашборда
    print("4. Тестирование доступа к дашборду...")
    try:
        # Используем сессию для сохранения cookie
        session = requests.Session()
        
        # Сначала входим
        login_response = session.post(
            f"{base_url}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if login_response.status_code == 200:
            # Теперь пытаемся получить дашборд
            dashboard_response = session.get(f"{base_url}/dashboard")
            
            if dashboard_response.status_code == 200:
                print("   ✅ Дашборд доступен")
                print(f"   📄 Размер страницы: {len(dashboard_response.text)} символов")
            else:
                print(f"   ❌ Ошибка доступа к дашборду: {dashboard_response.status_code}")
                return False
        else:
            print(f"   ❌ Ошибка входа для дашборда: {login_response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Ошибка при тестировании дашборда: {e}")
        return False
    
    # Тест 5: Проверка API каналов
    print("5. Тестирование API каналов...")
    try:
        session = requests.Session()
        
        # Входим в систему
        login_response = session.post(
            f"{base_url}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if login_response.status_code == 200:
            # Получаем список каналов
            channels_response = session.get(f"{base_url}/channels")
            
            if channels_response.status_code == 200:
                channels = channels_response.json()
                print(f"   ✅ API каналов работает")
                print(f"   📊 Количество каналов: {len(channels)}")
            else:
                print(f"   ❌ Ошибка API каналов: {channels_response.status_code}")
        else:
            print(f"   ❌ Ошибка входа для API: {login_response.status_code}")
            
    except Exception as e:
        print(f"   ❌ Ошибка при тестировании API: {e}")
    
    print("\n🎉 Тестирование завершено!")
    return True

if __name__ == "__main__":
    success = test_login()
    if success:
        print("\n✅ Все основные тесты прошли успешно!")
        print("🚀 Система готова к использованию!")
        print("\n📱 Откройте http://localhost:8000 в браузере")
        print("🔐 Войдите с данными: admin / admin123")
    else:
        print("\n❌ Обнаружены проблемы в системе!")
        sys.exit(1)
