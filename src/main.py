from src.api import HHAPI, EMPLOYER_IDS, ALTERNATIVE_EMPLOYER_IDS
from src.database import Database, create_tables
from src.api import HHAPI, EMPLOYER_IDS
from src.models import Employer, Vacancy
from src.db_manager import DBManager
import time
import logging
from typing import List


def setup_logging() -> None:
    """Настройка логирования"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def load_data_to_database() -> tuple[int, int]:
    """
    Загрузка данных о компаниях и вакансиях в базу данных

    Returns:
        Кортеж (количество компаний, количество вакансий)
    """
    setup_logging()
    logger = logging.getLogger(__name__)

    # Инициализация базы данных
    db = Database()

    try:
        # Создание базы данных (если не существует)
        db.create_database('hh_vacancies')

        # Подключение к конкретной базе данных
        db.config['database'] = 'hh_vacancies'
        db.connect()

        # Создание таблиц
        create_tables(db)

        # Инициализация менеджера БД
        db_manager = DBManager(db)

        # Инициализация API
        hh_api = HHAPI()

        logger.info("Начинаем загрузку данных с hh.ru...")

        all_employers = []
        all_vacancies = []

        # Сначала пробуем основные ID
        working_ids = []
        for employer_id in EMPLOYER_IDS:
            employer_data = hh_api.get_employer(employer_id)
            if employer_data:
                working_ids.append(employer_id)
                logger.info(f"✅ ID {employer_id} работает: {employer_data.get('name')}")
            else:
                logger.warning(f"❌ ID {employer_id} не работает")

        # Если мало рабочих ID, добавляем альтернативные
        if len(working_ids) < 5:
            logger.info("Добавляем альтернативные ID компаний...")
            for employer_id in ALTERNATIVE_EMPLOYER_IDS[:10]:  # Берем первые 10 альтернативных
                if len(working_ids) >= 10:  # Ограничиваем 10 компаниями
                    break
                if employer_id not in working_ids:
                    employer_data = hh_api.get_employer(employer_id)
                    if employer_data:
                        working_ids.append(employer_id)
                        logger.info(f"✅ Альтернативный ID {employer_id} работает: {employer_data.get('name')}")

        logger.info(f"📊 Будем обрабатывать {len(working_ids)} компаний")

        # Загрузка данных по рабочим компаниям
        for i, employer_id in enumerate(working_ids, 1):
            try:
                logger.info(f"[{i}/{len(working_ids)}] Обрабатываем компанию с ID: {employer_id}")

                # Получаем данные о компании
                employer_data = hh_api.get_employer(employer_id)
                if employer_data:
                    employer = Employer.from_json(employer_data)
                    all_employers.append(employer)
                    logger.info(f"✓ Собрана компания: {employer.name}")
                else:
                    logger.warning(f"✗ Не удалось получить данные компании ID: {employer_id}")
                    continue

                # Получаем вакансии компании
                vacancies_data = hh_api.get_all_employer_vacancies(employer_id, max_vacancies=30)
                vacancy_count = 0

                for vacancy_data in vacancies_data:
                    try:
                        vacancy = Vacancy.from_json(vacancy_data)
                        all_vacancies.append(vacancy)
                        vacancy_count += 1
                    except Exception as e:
                        logger.debug(f"Пропущена вакансия: {e}")
                        continue

                logger.info(f"✓ Собрано вакансий: {vacancy_count} для {employer.name}")

                # Пауза между запросами для соблюдения лимитов API
                time.sleep(0.5)

            except Exception as e:
                logger.error(f"✗ Ошибка при обработке компании {employer_id}: {e}")
                continue

        # Массовая вставка данных
        logger.info(f"Загружаем данные в БД: {len(all_employers)} компаний, {len(all_vacancies)} вакансий")

        employers_count = db_manager.insert_employer_batch(all_employers)
        vacancies_count = db_manager.insert_vacancy_batch(all_vacancies)

        logger.info(f"✓ Данные успешно загружены: {employers_count} компаний, {vacancies_count} вакансий")

        return employers_count, vacancies_count

    except Exception as e:
        logger.error(f"✗ Критическая ошибка при загрузке данных: {e}")
        return 0, 0
    finally:
        if db.connection:
            db.disconnect()


def demo_db_operations() -> None:
    """Демонстрация работы с базой данных"""
    db = Database()

    try:
        db.config['database'] = 'hh_vacancies'
        db.connect()

        db_manager = DBManager(db)

        print("\n" + "=" * 60)
        print("ДЕМОНСТРАЦИЯ РАБОТЫ С БАЗОЙ ДАННЫХ")
        print("=" * 60)

        # 1. Компании и количество вакансий
        print("\n📊 КОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ:")
        print("-" * 40)
        companies = db_manager.get_companies_and_vacancies_count()
        for company, count in companies:
            print(f"   {company}: {count} вакансий")

        # 2. Средняя зарплата
        avg_salary = db_manager.get_avg_salary()
        print(f"\n💰 СРЕДНЯЯ ЗАРПЛАТА: {avg_salary:,.2f} RUR")

        # 3. Вакансии с зарплатой выше средней
        print(f"\n🚀 ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ ({avg_salary:,.2f} RUR):")
        print("-" * 60)
        high_salary_vacancies = db_manager.get_vacancies_with_higher_salary()[:5]
        for company, title, salary_from, salary_to, currency, url in high_salary_vacancies:
            salary_text = format_salary(salary_from, salary_to, currency)
            print(f"   {company}: {title}")
            print(f"     💰 {salary_text}")
            print()

        # 4. Поиск по ключевому слову
        print("\n🔍 ПОИСК ВАКАНСИЙ ПО СЛОВУ 'PYTHON':")
        print("-" * 40)
        python_vacancies = db_manager.get_vacancies_with_keyword('python')[:5]
        for company, title, salary_from, salary_to, currency, url in python_vacancies:
            salary_text = format_salary(salary_from, salary_to, currency)
            print(f"   {company}: {title} - {salary_text}")

        # 5. Вакансии конкретной компании
        print("\n🏢 ВАКАНСИИ КОМПАНИИ 'СБЕР':")
        print("-" * 40)
        sber_vacancies = db_manager.get_vacancies_by_company('сбер')[:3]
        for title, salary_from, salary_to, currency, url in sber_vacancies:
            salary_text = format_salary(salary_from, salary_to, currency)
            print(f"   {title} - {salary_text}")

    except Exception as e:
        print(f"✗ Ошибка при демонстрации: {e}")
    finally:
        if db.connection:
            db.disconnect()


def format_salary(salary_from: int, salary_to: int, currency: str) -> str:
    """
    Форматирование зарплаты для красивого вывода

    Args:
        salary_from: Зарплата от
        salary_to: Зарплата до
        currency: Валюта

    Returns:
        Отформатированная строка зарплаты
    """
    if salary_from > 0 and salary_to > 0:
        return f"{salary_from:,} - {salary_to:,} {currency}"
    elif salary_from > 0:
        return f"от {salary_from:,} {currency}"
    elif salary_to > 0:
        return f"до {salary_to:,} {currency}"
    else:
        return "не указана"


def interactive_menu() -> None:
    """Интерактивное меню для работы с базой данных"""
    db = Database()

    try:
        db.config['database'] = 'hh_vacancies'
        db.connect()
        db_manager = DBManager(db)

        while True:
            print("\n" + "=" * 50)
            print("МЕНЮ РАБОТЫ С БАЗОЙ ДАННЫХ ВАКАНСИЙ")
            print("=" * 50)
            print("1. Показать компании и количество вакансий")
            print("2. Показать все вакансии")
            print("3. Показать среднюю зарплату")
            print("4. Найти вакансии с зарплатой выше средней")
            print("5. Поиск вакансий по ключевому слову")
            print("6. Найти вакансии компании")
            print("0. Выход")
            print("-" * 50)

            choice = input("Выберите опцию: ").strip()

            if choice == '1':
                print("\n📊 КОМПАНИИ И КОЛИЧЕСТВО ВАКАНСИЙ:")
                print("-" * 40)
                companies = db_manager.get_companies_and_vacancies_count()
                for company, count in companies:
                    print(f"   {company}: {count} вакансий")

            elif choice == '2':
                print("\n📋 ВСЕ ВАКАНСИИ (первые 10):")
                print("-" * 60)
                vacancies = db_manager.get_all_vacancies()[:10]
                for company, title, salary_from, salary_to, currency, url in vacancies:
                    salary_text = format_salary(salary_from, salary_to, currency)
                    print(f"   {company}: {title}")
                    print(f"     💰 {salary_text}")
                    print(f"     🔗 {url}")
                    print()

            elif choice == '3':
                avg_salary = db_manager.get_avg_salary()
                print(f"\n💰 СРЕДНЯЯ ЗАРПЛАТА: {avg_salary:,.2f} RUR")

            elif choice == '4':
                avg_salary = db_manager.get_avg_salary()
                print(f"\n🚀 ВАКАНСИИ С ЗАРПЛАТОЙ ВЫШЕ СРЕДНЕЙ ({avg_salary:,.2f} RUR):")
                print("-" * 60)
                vacancies = db_manager.get_vacancies_with_higher_salary()[:10]
                for company, title, salary_from, salary_to, currency, url in vacancies:
                    salary_text = format_salary(salary_from, salary_to, currency)
                    print(f"   {company}: {title}")
                    print(f"     💰 {salary_text}")
                    print()

            elif choice == '5':
                keyword = input("Введите ключевое слово для поиска: ").strip()
                if keyword:
                    print(f"\n🔍 РЕЗУЛЬТАТЫ ПОИСКА ПО СЛОВУ '{keyword.upper()}':")
                    print("-" * 60)
                    vacancies = db_manager.get_vacancies_with_keyword(keyword)[:10]
                    for company, title, salary_from, salary_to, currency, url in vacancies:
                        salary_text = format_salary(salary_from, salary_to, currency)
                        print(f"   {company}: {title} - {salary_text}")
                else:
                    print("❌ Пожалуйста, введите ключевое слово")

            elif choice == '6':
                company_name = input("Введите название компании: ").strip()
                if company_name:
                    print(f"\n🏢 ВАКАНСИИ КОМПАНИИ '{company_name.upper()}':")
                    print("-" * 60)
                    vacancies = db_manager.get_vacancies_by_company(company_name)[:10]
                    for title, salary_from, salary_to, currency, url in vacancies:
                        salary_text = format_salary(salary_from, salary_to, currency)
                        print(f"   {title} - {salary_text}")
                else:
                    print("❌ Пожалуйста, введите название компании")

            elif choice == '0':
                print("👋 До свидания!")
                break

            else:
                print("❌ Неверный выбор. Попробуйте снова.")

            input("\nНажмите Enter для продолжения...")

    except Exception as e:
        print(f"✗ Ошибка: {e}")
    finally:
        if db.connection:
            db.disconnect()


if __name__ == "__main__":
    print("=" * 60)
    print("ПРОЕКТ: БАЗА ДАННЫХ ВАКАНСИЙ HH.RU")
    print("=" * 60)

    # Загрузка данных
    employers_count, vacancies_count = load_data_to_database()

    if employers_count > 0 and vacancies_count > 0:
        # Демонстрация работы
        demo_db_operations()

        # Интерактивное меню
        interactive_menu()
    else:
        print("❌ Не удалось загрузить данные. Проверьте настройки и подключение.")