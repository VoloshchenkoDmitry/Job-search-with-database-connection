#!/usr/bin/env python3
"""
Упрощенная версия для отладки
"""

import sys
import os

sys.path.append(os.path.dirname(__file__))

from database import Database, create_tables
from api import HHAPI, EMPLOYER_IDS
from models import Employer, Vacancy
from db_manager import DBManager
import time
import logging


def setup_logging():
    """Настройка логирования"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def simple_load():
    """Упрощенная загрузка данных"""
    setup_logging()
    logger = logging.getLogger(__name__)

    print("🔧 Инициализация базы данных...")

    try:
        # Создаем и подключаемся к базе
        db = Database()
        db.create_database('hh_vacancies')
        db.config['database'] = 'hh_vacancies'
        db.connect()

        # Создаем таблицы
        create_tables(db)
        db_manager = DBManager(db)

        print("🔧 Инициализация API...")
        hh_api = HHAPI()

        # Тестируем получение одной компании
        print("🔧 Тестируем получение данных компании...")
        test_employer_id = EMPLOYER_IDS[0]  # Первая компания в списке
        employer_data = hh_api.get_employer(test_employer_id)

        if employer_data:
            employer = Employer.from_json(employer_data)
            print(f"✅ Получена компания: {employer.name}")

            # Сохраняем в базу
            success = db_manager.insert_employer(employer)
            if success:
                print("✅ Компания сохранена в базу")
            else:
                print("❌ Ошибка сохранения компании")

            # Тестируем получение вакансий
            print("🔧 Тестируем получение вакансий...")
            vacancies_data = hh_api.get_all_employer_vacancies(test_employer_id, max_vacancies=5)
            print(f"✅ Получено вакансий: {len(vacancies_data)}")

            for i, vacancy_data in enumerate(vacancies_data[:3]):  # Только первые 3
                try:
                    vacancy = Vacancy.from_json(vacancy_data)
                    success = db_manager.insert_vacancy(vacancy)
                    if success:
                        print(f"✅ Вакансия {i + 1} сохранена: {vacancy.title}")
                    else:
                        print(f"❌ Ошибка сохранения вакансии {i + 1}")
                except Exception as e:
                    print(f"❌ Ошибка обработки вакансии: {e}")

        else:
            print("❌ Не удалось получить данные компании")

        # Тестируем запросы к базе
        print("\n🔧 Тестируем запросы к базе...")
        companies = db_manager.get_companies_and_vacancies_count()
        print(f"✅ Компаний в базе: {len(companies)}")

        for company, count in companies:
            print(f"   {company}: {count} вакансий")

        db.disconnect()
        print("🎉 Тест завершен успешно!")

    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    print("=" * 50)
    print("УПРОЩЕННЫЙ ТЕСТ СИСТЕМЫ")
    print("=" * 50)
    simple_load()