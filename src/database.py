import psycopg2
from configparser import ConfigParser
from typing import Optional, Dict, Any, List
import sys
import os


class Database:
    """Класс для работы с базой данных PostgreSQL"""

    def __init__(self, config_file: str = 'config/database.ini'):
        """
        Инициализация подключения к базе данных

        Args:
            config_file: Путь к файлу конфигурации
        """
        self.config = self._load_config(config_file)
        self.connection = None
        self.cursor = None

    def _load_config(self, filename: str) -> Dict[str, Any]:
        """
        Загрузка конфигурации из файла

        Args:
            filename: Путь к файлу конфигурации

        Returns:
            Словарь с параметрами подключения

        Raises:
            Exception: Если файл конфигурации не найден или поврежден
        """
        if not os.path.exists(filename):
            raise FileNotFoundError(f"Config file {filename} not found")

        print(f"🔧 Читаем конфигурационный файл: {filename}")

        # Пробуем разные кодировки
        encodings = ['utf-8', 'utf-8-sig', 'cp1251', 'latin-1', 'utf-16']

        for encoding in encodings:
            try:
                with open(filename, 'r', encoding=encoding) as f:
                    content = f.read()

                print(f"✅ Файл прочитан в кодировке: {encoding}")

                # Удаляем BOM если есть
                if content.startswith('\ufeff'):
                    content = content[1:]

                parser = ConfigParser()
                parser.read_string(content)

                if parser.has_section('postgresql'):
                    config = {}
                    params = parser.items('postgresql')
                    for param in params:
                        config[param[0]] = param[1]

                    print(f"✅ Конфигурация загружена: {list(config.keys())}")
                    return config
                else:
                    print(f"❌ Секция [postgresql] не найдена в кодировке {encoding}")

            except UnicodeDecodeError:
                print(f"❌ Ошибка кодировки {encoding}, пробуем следующую...")
                continue
            except Exception as e:
                print(f"❌ Ошибка при чтении в кодировке {encoding}: {e}")
                continue

        raise Exception(f'Не удалось прочитать config file {filename} ни в одной из кодировок: {encodings}')

    def connect(self) -> None:
        """Установка подключения к базе данных"""
        try:
            # Добавляем параметры для работы с кодировкой
            self.connection = psycopg2.connect(
                **self.config,
                client_encoding='UTF8'
            )
            self.cursor = self.connection.cursor()
            print("✅ Подключение к базе данных установлено")
        except psycopg2.Error as e:
            print(f"❌ Ошибка подключения к PostgreSQL: {e}")
            # Выводим подробную информацию об ошибке
            print(f"   Конфигурация: host={self.config.get('host')}, database={self.config.get('database')}")
            raise

    def disconnect(self) -> None:
        """Закрытие подключения к базе данных"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("✅ Подключение к базе данных закрыто")

    def execute_query(self, query: str, params: Optional[tuple] = None) -> None:
        """
        Выполнение SQL запроса

        Args:
            query: SQL запрос
            params: Параметры запроса

        Raises:
            psycopg2.Error: Если произошла ошибка при выполнении запроса
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.connection.commit()
        except psycopg2.Error as e:
            self.connection.rollback()
            print(f"❌ Ошибка выполнения запроса: {e}")
            print(f"   Запрос: {query[:100]}...")
            raise

    def fetch_all(self, query: str, params: Optional[tuple] = None) -> List[tuple]:
        """
        Выполнение запроса и возврат всех результатов

        Args:
            query: SQL запрос
            params: Параметры запроса

        Returns:
            Список результатов

        Raises:
            psycopg2.Error: Если произошла ошибка при выполнении запроса
        """
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except psycopg2.Error as e:
            print(f"❌ Ошибка получения данных: {e}")
            raise

    def create_database(self, db_name: str) -> None:
        """
        Создание базы данных

        Args:
            db_name: Имя базы данных

        Raises:
            psycopg2.Error: Если произошла ошибка при создании базы данных
        """
        # Временное подключение к postgres для создания БД
        temp_config = self.config.copy()
        temp_config['database'] = 'postgres'

        try:
            conn = psycopg2.connect(**temp_config)
            conn.autocommit = True
            cursor = conn.cursor()

            # Проверяем существование БД
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
            exists = cursor.fetchone()

            if not exists:
                cursor.execute(f"CREATE DATABASE {db_name} ENCODING 'UTF8'")
                print(f"✅ База данных {db_name} создана успешно")
            else:
                print(f"✅ База данных {db_name} уже существует")

            cursor.close()
            conn.close()

        except psycopg2.Error as e:
            print(f"❌ Ошибка создания базы данных: {e}")
            # Показываем детали конфигурации для отладки
            print(f"   Конфигурация: { {k: v for k, v in temp_config.items() if k != 'password'} }")
            raise


def create_tables(db: Database) -> None:
    """
    Создание таблиц в базе данных

    Args:
        db: Экземпляр класса Database

    Raises:
        psycopg2.Error: Если произошла ошибка при создании таблиц
    """
    # Таблица компаний
    create_employers_table = """
    CREATE TABLE IF NOT EXISTS employers (
        employer_id INTEGER PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        url VARCHAR(500),
        description TEXT,
        open_vacancies INTEGER DEFAULT 0,
        trusted BOOLEAN DEFAULT FALSE,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    # Таблица вакансий
    create_vacancies_table = """
    CREATE TABLE IF NOT EXISTS vacancies (
        vacancy_id INTEGER PRIMARY KEY,
        employer_id INTEGER NOT NULL REFERENCES employers(employer_id) ON DELETE CASCADE,
        title VARCHAR(255) NOT NULL,
        salary_from INTEGER,
        salary_to INTEGER,
        currency VARCHAR(10),
        url VARCHAR(500),
        requirement TEXT,
        responsibility TEXT,
        experience VARCHAR(100),
        employment_type VARCHAR(100),
        schedule VARCHAR(100),
        published_date TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """

    # Индексы для улучшения производительности
    create_indexes = """
    CREATE INDEX IF NOT EXISTS idx_employers_name ON employers(name);
    CREATE INDEX IF NOT EXISTS idx_vacancies_employer_id ON vacancies(employer_id);
    CREATE INDEX IF NOT EXISTS idx_vacancies_salary ON vacancies(salary_from, salary_to);
    CREATE INDEX IF NOT EXISTS idx_vacancies_title ON vacancies(title);
    CREATE INDEX IF NOT EXISTS idx_vacancies_published_date ON vacancies(published_date);
    """

    try:
        db.execute_query(create_employers_table)
        db.execute_query(create_vacancies_table)
        db.execute_query(create_indexes)
        print("✅ Таблицы и индексы созданы успешно")
    except psycopg2.Error as e:
        print(f"❌ Ошибка создания таблиц: {e}")
        raise