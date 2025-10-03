#!/usr/bin/env python3
"""
Тест подключения к базе данных и API
"""

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from configparser import ConfigParser
import psycopg2
import requests


def test_database_connection():
    """Тест подключения к базе данных"""
    print("🔍 Тестируем подключение к базе данных...")

    try:
        parser = ConfigParser()
        parser.read('config/database.ini')

        if parser.has_section('postgresql'):
            config = dict(parser.items('postgresql'))
            print(f"📋 Конфигурация: {config}")

            # Тестируем подключение к postgres
            temp_config = config.copy()
            temp_config['database'] = 'postgres'

            conn = psycopg2.connect(**temp_config)
            cursor = conn.cursor()

            # Проверяем существование базы
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'hh_vacancies'")
            exists = cursor.fetchone()

            if exists:
                print("✅ База данных hh_vacancies существует")
            else:
                print("❌ База данных hh_vacancies не существует")

            cursor.close()
            conn.close()
            return True

        else:
            print("❌ Секция postgresql не найдена в config/database.ini")
            return False

    except Exception as e:
        print(f"❌ Ошибка подключения к базе данных: {e}")
        return False


def test_api_connection():
    """Тест подключения к API hh.ru"""
    print("\n🔍 Тестируем подключение к API hh.ru...")

    try:
        response = requests.get('https://api.hh.ru/employers/1740', timeout=10)
        if response.status_code == 200:
            print("✅ API hh.ru доступен")
            data = response.json()
            print(f"✅ Тестовая компания: {data.get('name')}")
            return True
        else:
            print(f"❌ API вернул статус: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Ошибка подключения к API: {e}")
        return False


def create_simple_database():
    """Создание простой базы данных"""
    print("\n🔧 Создаем базу данных...")

    try:
        parser = ConfigParser()
        parser.read('config/database.ini')
        config = dict(parser.items('postgresql'))

        # Подключаемся к postgres для создания БД
        temp_config = config.copy()
        temp_config['database'] = 'postgres'

        conn = psycopg2.connect(**temp_config)
        conn.autocommit = True
        cursor = conn.cursor()

        # Создаем базу если не существует
        cursor.execute("SELECT 1 FROM pg_database WHERE datname = 'hh_vacancies'")
        exists = cursor.fetchone()

        if not exists:
            cursor.execute("CREATE DATABASE hh_vacancies")
            print("✅ База данных hh_vacancies создана")
        else:
            print("✅ База данных hh_vacancies уже существует")

        cursor.close()
        conn.close()

        # Теперь подключаемся к новой базе
        config['database'] = 'hh_vacancies'
        conn = psycopg2.connect(**config)
        cursor = conn.cursor()

        # Создаем простые таблицы
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS employers (
            employer_id INTEGER PRIMARY KEY,
            name VARCHAR(255) NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS vacancies (
            vacancy_id INTEGER PRIMARY KEY,
            employer_id INTEGER REFERENCES employers(employer_id),
            title VARCHAR(255) NOT NULL
        )
        """)

        conn.commit()
        print("✅ Таблицы созданы успешно")

        cursor.close()
        conn.close()
        return True

    except Exception as e:
        print(f"❌ Ошибка создания базы данных: {e}")
        return False


if __name__ == "__main__":
    print("=" * 50)
    print("ТЕСТ СИСТЕМЫ")
    print("=" * 50)

    # Тестируем подключения
    db_ok = test_database_connection()
    api_ok = test_api_connection()

    if db_ok and api_ok:
        print("\n🎉 Все тесты пройдены! Создаем базу данных...")
        create_simple_database()
    else:
        print("\n💥 Есть проблемы с подключением")