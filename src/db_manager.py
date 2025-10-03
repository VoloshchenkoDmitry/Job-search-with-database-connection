from typing import List, Optional, Tuple, Any
from src.database import Database
import logging


class DBManager:
    """Класс для управления базой данных вакансий"""

    def __init__(self, db: Database):
        """
        Инициализация менеджера БД

        Args:
            db: Экземпляр класса Database
        """
        self.db = db
        self.logger = logging.getLogger(__name__)

    def insert_employer(self, employer) -> bool:
        """
        Вставка данных работодателя в БД

        Args:
            employer: Экземпляр Employer

        Returns:
            True если успешно, False если ошибка
        """
        query = """
        INSERT INTO employers (employer_id, name, url, description, open_vacancies, trusted)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (employer_id) DO UPDATE SET
            name = EXCLUDED.name,
            url = EXCLUDED.url,
            description = EXCLUDED.description,
            open_vacancies = EXCLUDED.open_vacancies,
            trusted = EXCLUDED.trusted,
            updated_at = CURRENT_TIMESTAMP
        """

        try:
            self.db.execute_query(query, (
                employer.employer_id,
                employer.name,
                employer.url,
                employer.description,
                employer.open_vacancies,
                employer.trusted
            ))
            return True
        except Exception as e:
            self.logger.error(f"Ошибка вставки работодателя {employer.employer_id}: {e}")
            return False

    def insert_vacancy(self, vacancy) -> bool:
        """
        Вставка данных вакансии в БД

        Args:
            vacancy: Экземпляр Vacancy

        Returns:
            True если успешно, False если ошибка
        """
        query = """
        INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from, salary_to, 
                              currency, url, requirement, responsibility, 
                              experience, employment_type, schedule, published_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (vacancy_id) DO UPDATE SET
            title = EXCLUDED.title,
            salary_from = EXCLUDED.salary_from,
            salary_to = EXCLUDED.salary_to,
            currency = EXCLUDED.currency,
            url = EXCLUDED.url,
            requirement = EXCLUDED.requirement,
            responsibility = EXCLUDED.responsibility,
            experience = EXCLUDED.experience,
            employment_type = EXCLUDED.employment_type,
            schedule = EXCLUDED.schedule,
            published_date = EXCLUDED.published_date,
            updated_at = CURRENT_TIMESTAMP
        """

        try:
            self.db.execute_query(query, (
                vacancy.vacancy_id,
                vacancy.employer_id,
                vacancy.title,
                vacancy.salary_from,
                vacancy.salary_to,
                vacancy.currency,
                vacancy.url,
                vacancy.requirement,
                vacancy.responsibility,
                vacancy.experience,
                vacancy.employment_type,
                vacancy.schedule,
                vacancy.published_date
            ))
            return True
        except Exception as e:
            self.logger.error(f"Ошибка вставки вакансии {vacancy.vacancy_id}: {e}")
            return False

    def insert_employer_batch(self, employers: list) -> int:
        """
        Массовая вставка работодателей

        Args:
            employers: Список экземпляров Employer

        Returns:
            Количество успешно добавленных работодателей
        """
        query = """
        INSERT INTO employers (employer_id, name, url, description, open_vacancies, trusted)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (employer_id) DO UPDATE SET
            name = EXCLUDED.name,
            url = EXCLUDED.url,
            description = EXCLUDED.description,
            open_vacancies = EXCLUDED.open_vacancies,
            trusted = EXCLUDED.trusted,
            updated_at = CURRENT_TIMESTAMP
        """

        data = [
            (e.employer_id, e.name, e.url, e.description, e.open_vacancies, e.trusted)
            for e in employers
        ]

        try:
            self.db.cursor.executemany(query, data)
            self.db.connection.commit()
            count = len(employers)
            self.logger.info(f"Добавлено работодателей: {count}")
            return count
        except Exception as e:
            self.db.connection.rollback()
            self.logger.error(f"Ошибка массовой вставки работодателей: {e}")
            return 0

    def insert_vacancy_batch(self, vacancies: list) -> int:
        """
        Массовая вставка вакансий

        Args:
            vacancies: Список экземпляров Vacancy

        Returns:
            Количество успешно добавленных вакансий
        """
        query = """
        INSERT INTO vacancies (vacancy_id, employer_id, title, salary_from, salary_to, 
                              currency, url, requirement, responsibility, 
                              experience, employment_type, schedule, published_date)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (vacancy_id) DO UPDATE SET
            title = EXCLUDED.title,
            salary_from = EXCLUDED.salary_from,
            salary_to = EXCLUDED.salary_to,
            currency = EXCLUDED.currency,
            url = EXCLUDED.url,
            requirement = EXCLUDED.requirement,
            responsibility = EXCLUDED.responsibility,
            experience = EXCLUDED.experience,
            employment_type = EXCLUDED.employment_type,
            schedule = EXCLUDED.schedule,
            published_date = EXCLUDED.published_date,
            updated_at = CURRENT_TIMESTAMP
        """

        data = [
            (v.vacancy_id, v.employer_id, v.title, v.salary_from, v.salary_to,
             v.currency, v.url, v.requirement, v.responsibility,
             v.experience, v.employment_type, v.schedule, v.published_date)
            for v in vacancies
        ]

        try:
            self.db.cursor.executemany(query, data)
            self.db.connection.commit()
            count = len(vacancies)
            self.logger.info(f"Добавлено вакансий: {count}")
            return count
        except Exception as e:
            self.db.connection.rollback()
            self.logger.error(f"Ошибка массовой вставки вакансий: {e}")
            return 0

    def get_companies_and_vacancies_count(self) -> List[Tuple[str, int]]:
        """
        Получение списка всех компаний и количества вакансий

        Returns:
            Список кортежей (название компании, количество вакансий)
        """
        query = """
        SELECT e.name, COUNT(v.vacancy_id) as vacancy_count
        FROM employers e
        LEFT JOIN vacancies v ON e.employer_id = v.employer_id
        GROUP BY e.employer_id, e.name
        ORDER BY vacancy_count DESC, e.name
        """

        try:
            return self.db.fetch_all(query)
        except Exception as e:
            self.logger.error(f"Ошибка получения компаний: {e}")
            return []

    def get_all_vacancies(self) -> List[Tuple[str, str, int, int, str, str]]:
        """
        Получение списка всех вакансий

        Returns:
            Список кортежей (компания, вакансия, зарплата от, зарплата до, валюта, ссылка)
        """
        query = """
        SELECT e.name, v.title, 
               COALESCE(v.salary_from, 0) as salary_from,
               COALESCE(v.salary_to, 0) as salary_to,
               COALESCE(v.currency, 'RUR') as currency,
               v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.employer_id
        ORDER BY e.name, v.title
        """

        try:
            return self.db.fetch_all(query)
        except Exception as e:
            self.logger.error(f"Ошибка получения вакансий: {e}")
            return []

    def get_avg_salary(self) -> float:
        """
        Получение средней зарплаты по вакансиям

        Returns:
            Средняя зарплата
        """
        query = """
        SELECT AVG((COALESCE(salary_from, 0) + COALESCE(salary_to, 0)) / 2) as avg_salary
        FROM vacancies
        WHERE (salary_from IS NOT NULL OR salary_to IS NOT NULL)
        AND (salary_from > 0 OR salary_to > 0)
        """

        try:
            result = self.db.fetch_all(query)
            return round(result[0][0], 2) if result and result[0][0] else 0.0
        except Exception as e:
            self.logger.error(f"Ошибка расчета средней зарплаты: {e}")
            return 0.0

    def get_vacancies_with_higher_salary(self) -> List[Tuple[str, str, int, int, str, str]]:
        """
        Получение вакансий с зарплатой выше средней

        Returns:
            Список вакансий с высокой зарплатой
        """
        avg_salary = self.get_avg_salary()

        query = """
        SELECT e.name, v.title, 
               COALESCE(v.salary_from, 0) as salary_from,
               COALESCE(v.salary_to, 0) as salary_to,
               COALESCE(v.currency, 'RUR') as currency,
               v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.employer_id
        WHERE (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2 > %s
        ORDER BY (COALESCE(v.salary_from, 0) + COALESCE(v.salary_to, 0)) / 2 DESC
        """

        try:
            return self.db.fetch_all(query, (avg_salary,))
        except Exception as e:
            self.logger.error(f"Ошибка получения вакансий с высокой зарплатой: {e}")
            return []

    def get_vacancies_with_keyword(self, keyword: str) -> List[Tuple[str, str, int, int, str, str]]:
        """
        Получение вакансий по ключевому слову

        Args:
            keyword: Ключевое слово для поиска

        Returns:
            Список вакансий, содержащих ключевое слово
        """
        query = """
        SELECT e.name, v.title, 
               COALESCE(v.salary_from, 0) as salary_from,
               COALESCE(v.salary_to, 0) as salary_to,
               COALESCE(v.currency, 'RUR') as currency,
               v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.employer_id
        WHERE LOWER(v.title) LIKE %s OR LOWER(v.requirement) LIKE %s
        ORDER BY e.name, v.title
        """

        search_pattern = f"%{keyword.lower()}%"
        try:
            return self.db.fetch_all(query, (search_pattern, search_pattern))
        except Exception as e:
            self.logger.error(f"Ошибка поиска вакансий по ключевому слову '{keyword}': {e}")
            return []

    def get_vacancies_by_company(self, company_name: str) -> List[Tuple[str, str, int, int, str]]:
        """
        Получение вакансий конкретной компании

        Args:
            company_name: Название компании

        Returns:
            Список вакансий компании
        """
        query = """
        SELECT v.title, 
               COALESCE(v.salary_from, 0) as salary_from,
               COALESCE(v.salary_to, 0) as salary_to,
               COALESCE(v.currency, 'RUR') as currency,
               v.url
        FROM vacancies v
        JOIN employers e ON v.employer_id = e.employer_id
        WHERE LOWER(e.name) LIKE %s
        ORDER BY v.title
        """

        search_pattern = f"%{company_name.lower()}%"
        try:
            return self.db.fetch_all(query, (search_pattern,))
        except Exception as e:
            self.logger.error(f"Ошибка получения вакансий компании '{company_name}': {e}")
            return []