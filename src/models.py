from dataclasses import dataclass
from typing import Optional
from datetime import datetime
import html
import re


@dataclass
class Employer:
    """Модель работодателя"""

    employer_id: int
    name: str
    url: Optional[str] = None
    description: Optional[str] = None
    open_vacancies: Optional[int] = None
    trusted: bool = False

    @classmethod
    def from_json(cls, data: dict) -> 'Employer':
        """
        Создание экземпляра из JSON данных

        Args:
            data: JSON данные работодателя

        Returns:
            Экземпляр Employer
        """
        # Очистка описания от HTML тегов
        description = data.get('description')
        if description:
            description = cls.clean_html(description)
            # Ограничение длины описания
            if len(description) > 1000:
                description = description[:1000] + '...'

        return cls(
            employer_id=data['id'],
            name=data['name'],
            url=data.get('alternate_url'),
            description=description,
            open_vacancies=data.get('open_vacancies', 0),
            trusted=data.get('trusted', False)
        )

    @staticmethod
    def clean_html(text: str) -> str:
        """
        Очистка текста от HTML тегов

        Args:
            text: Текст с HTML разметкой

        Returns:
            Очищенный текст
        """
        # Декодирование HTML entities
        text = html.unescape(text)
        # Удаление HTML тегов
        text = re.sub(r'<[^>]+>', '', text)
        # Удаление лишних пробелов
        text = re.sub(r'\s+', ' ', text).strip()
        return text


@dataclass
class Vacancy:
    """Модель вакансии"""

    vacancy_id: int
    employer_id: int
    title: str
    salary_from: Optional[int] = None
    salary_to: Optional[int] = None
    currency: Optional[str] = None
    url: Optional[str] = None
    requirement: Optional[str] = None
    responsibility: Optional[str] = None
    experience: Optional[str] = None
    employment_type: Optional[str] = None
    schedule: Optional[str] = None
    published_date: Optional[datetime] = None

    @classmethod
    def from_json(cls, data: dict) -> 'Vacancy':
        """
        Создание экземпляра из JSON данных

        Args:
            data: JSON данные вакансии

        Returns:
            Экземпляр Vacancy

        Raises:
            ValueError: Если отсутствуют обязательные поля
        """
        if 'id' not in data or 'employer' not in data or 'name' not in data:
            raise ValueError("Invalid vacancy data: missing required fields")

        salary = data.get('salary')
        salary_from = salary['from'] if salary else None
        salary_to = salary['to'] if salary else None
        currency = salary['currency'] if salary else None

        # Очистка текстовых полей от HTML
        requirement = data.get('snippet', {}).get('requirement')
        if requirement:
            requirement = Employer.clean_html(requirement)
            if len(requirement) > 1500:
                requirement = requirement[:1500] + '...'

        responsibility = data.get('snippet', {}).get('responsibility')
        if responsibility:
            responsibility = Employer.clean_html(responsibility)
            if len(responsibility) > 1500:
                responsibility = responsibility[:1500] + '...'

        # Обработка даты публикации
        published_date = None
        if data.get('published_at'):
            try:
                published_date = datetime.fromisoformat(data['published_at'].replace('Z', '+00:00'))
            except ValueError:
                published_date = datetime.now()

        return cls(
            vacancy_id=data['id'],
            employer_id=data['employer']['id'],
            title=data['name'],
            salary_from=salary_from,
            salary_to=salary_to,
            currency=currency,
            url=data.get('alternate_url'),
            requirement=requirement,
            responsibility=responsibility,
            experience=data.get('experience', {}).get('name'),
            employment_type=data.get('employment', {}).get('name'),
            schedule=data.get('schedule', {}).get('name'),
            published_date=published_date
        )

    @property
    def avg_salary(self) -> Optional[float]:
        """
        Расчет средней зарплаты

        Returns:
            Средняя зарплата или None если данные отсутствуют
        """
        if self.salary_from and self.salary_to:
            return (self.salary_from + self.salary_to) / 2
        elif self.salary_from:
            return float(self.salary_from)
        elif self.salary_to:
            return float(self.salary_to)
        return None