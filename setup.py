#!/usr/bin/env python3
"""
Автоматическая настройка проекта
"""

import os
import getpass


def setup_project():
    """Настройка проекта"""
    print("=" * 50)
    print("НАСТРОЙКА ПРОЕКТА БАЗЫ ДАННЫХ")
    print("=" * 50)

    # Создаем папку config если не существует
    os.makedirs('config', exist_ok=True)

    # Запрашиваем данные для подключения
    print("\n📝 Введите данные для подключения к PostgreSQL:")
    host = input("Хост [localhost]: ").strip() or "localhost"
    database = input("Имя базы данных [hh_vacancies]: ").strip() or "hh_vacancies"
    user = input("Пользователь [postgres]: ").strip() or "postgres"
    password = getpass.getpass("Пароль: ")
    port = input("Порт [5432]: ").strip() or "5432"

    # Создаем конфигурационный файл
    config_content = f"""[postgresql]
host={host}
database={database}
user={user}
password={password}
port={port}
"""

    with open('config/database.ini', 'w', encoding='utf-8') as f:
        f.write(config_content)

    print("\n✅ Конфигурационный файл создан!")

    # Проверяем подключение
    print("\n🔧 Проверяем подключение к базе данных...")
    try:
        from src.database import Database

        db = Database()
        db.create_database('hh_vacancies')
        db.config['database'] = 'hh_vacancies'
        db.connect()

        from src.database import create_tables
        create_tables(db)

        db.disconnect()
        print("🎉 Настройка завершена успешно!")
        print("\nТеперь вы можете запустить проект:")
        print("python run.py")

    except Exception as e:
        print(f"❌ Ошибка при настройке: {e}")
        print("\nПроверьте:")
        print("1. Запущен ли PostgreSQL")
        print("2. Правильность введенных данных")
        print("3. Доступность базы данных")


if __name__ == "__main__":
    setup_project()