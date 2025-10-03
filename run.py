#!/usr/bin/env python3
"""
Точка входа для проекта базы данных вакансий hh.ru
"""

import sys
import os

# Добавляем src в путь для импорта
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from src.main import load_data_to_database, demo_db_operations, interactive_menu


def main():
    """Основная функция запуска проекта"""
    print("=" * 60)
    print("ПРОЕКТ: БАЗА ДАННЫХ ВАКАНСИЙ HH.RU")
    print("=" * 60)

    try:
        # Загрузка данных
        print("🔄 Загрузка данных с hh.ru...")
        employers_count, vacancies_count = load_data_to_database()

        if employers_count > 0 and vacancies_count > 0:
            print(f"✅ Успешно загружено: {employers_count} компаний, {vacancies_count} вакансий")

            # Демонстрация работы
            demo_db_operations()

            # Интерактивное меню
            interactive_menu()
        else:
            print("❌ Не удалось загрузить данные. Проверьте:")
            print("   - Подключение к интернету")
            print("   - Настройки базы данных в config/database.ini")
            print("   - Доступность API hh.ru")

    except KeyboardInterrupt:
        print("\n👋 Программа завершена пользователем")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()