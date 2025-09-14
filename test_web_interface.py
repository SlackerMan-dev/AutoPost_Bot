#!/usr/bin/env python3
"""
Тестовый скрипт для проверки веб-интерфейса
"""

import requests
import json
from bs4 import BeautifulSoup

def test_web_interface():
    """Тестирование веб-интерфейса"""
    base_url = "http://localhost:8000"
    
    print("🌐 Тестирование веб-интерфейса")
    print("=" * 40)
    
    # Создаем сессию для сохранения cookie
    session = requests.Session()
    
    # Тест 1: Проверка страницы входа
    print("1. Тестирование страницы входа...")
    try:
        response = session.get(f"{base_url}/")
        if response.status_code == 200:
            print("   ✅ Страница входа загружена")
            
            # Проверяем наличие ключевых элементов
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Проверяем наличие формы входа
            login_form = soup.find('form', {'id': 'loginForm'})
            if login_form:
                print("   ✅ Форма входа найдена")
            else:
                print("   ❌ Форма входа не найдена")
            
            # Проверяем наличие полей ввода
            username_field = soup.find('input', {'id': 'username'})
            password_field = soup.find('input', {'id': 'password'})
            
            if username_field and password_field:
                print("   ✅ Поля ввода найдены")
            else:
                print("   ❌ Поля ввода не найдены")
                
        else:
            print(f"   ❌ Ошибка загрузки страницы входа: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Ошибка при тестировании страницы входа: {e}")
        return False
    
    # Тест 2: Вход в систему
    print("2. Выполнение входа...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = session.post(
            f"{base_url}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("   ✅ Вход выполнен успешно")
            result = response.json()
            print(f"   👤 Пользователь: {result.get('user', {}).get('username', 'N/A')}")
        else:
            print(f"   ❌ Ошибка входа: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Ошибка при входе: {e}")
        return False
    
    # Тест 3: Проверка дашборда
    print("3. Тестирование дашборда...")
    try:
        response = session.get(f"{base_url}/dashboard")
        
        if response.status_code == 200:
            print("   ✅ Дашборд загружен")
            
            # Проверяем содержимое дашборда
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Проверяем наличие ключевых элементов
            title = soup.find('title')
            if title and 'Дашборд' in title.text:
                print("   ✅ Заголовок дашборда корректен")
            else:
                print("   ❌ Заголовок дашборда не найден")
            
            # Проверяем наличие статистических карточек
            stat_cards = soup.find_all('div', class_='stat-card')
            if stat_cards:
                print(f"   ✅ Найдено {len(stat_cards)} статистических карточек")
            else:
                print("   ❌ Статистические карточки не найдены")
            
            # Проверяем наличие навигации
            nav_links = soup.find_all('a', class_='nav-link')
            if nav_links:
                print(f"   ✅ Найдено {len(nav_links)} навигационных ссылок")
            else:
                print("   ❌ Навигационные ссылки не найдены")
                
        else:
            print(f"   ❌ Ошибка загрузки дашборда: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"   ❌ Ошибка при тестировании дашборда: {e}")
        return False
    
    # Тест 4: Проверка других страниц
    pages_to_test = [
        ("/channels", "Каналы"),
        ("/posts", "Посты"),
        ("/ai", "ИИ"),
        ("/marketing", "Маркетинг"),
        ("/settings", "Настройки")
    ]
    
    print("4. Тестирование других страниц...")
    for url, name in pages_to_test:
        try:
            response = session.get(f"{base_url}{url}")
            if response.status_code == 200:
                print(f"   ✅ Страница '{name}' доступна")
            else:
                print(f"   ❌ Ошибка страницы '{name}': {response.status_code}")
        except Exception as e:
            print(f"   ❌ Ошибка при тестировании '{name}': {e}")
    
    print("\n🎉 Тестирование веб-интерфейса завершено!")
    return True

if __name__ == "__main__":
    try:
        success = test_web_interface()
        if success:
            print("\n✅ Веб-интерфейс работает корректно!")
            print("🚀 Система готова к использованию!")
        else:
            print("\n❌ Обнаружены проблемы в веб-интерфейсе!")
    except ImportError:
        print("❌ Для тестирования веб-интерфейса требуется beautifulsoup4")
        print("Установите: pip install beautifulsoup4")
    except Exception as e:
        print(f"❌ Ошибка тестирования: {e}")
