import requests
from typing import Dict, List, Optional, Any
import time
import logging


class HHAPI:
    """Класс для работы с API HeadHunter"""

    BASE_URL = "https://api.hh.ru/"

    def __init__(self):
        """Инициализация API клиента"""
        self.session = requests.Session()
        # Обновляем User-Agent на более корректный
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
        })
        self.logger = self._setup_logger()

    def _setup_logger(self) -> logging.Logger:
        """Настройка логгера"""
        logger = logging.getLogger(__name__)
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger

    def get_employer(self, employer_id: int) -> Optional[Dict[str, Any]]:
        """
        Получение информации о работодателе

        Args:
            employer_id: ID работодателя

        Returns:
            Словарь с информацией о работодателе или None
        """
        url = f"{self.BASE_URL}employers/{employer_id}"

        try:
            response = self.session.get(url, timeout=10)

            if response.status_code == 404:
                self.logger.warning(f"Работодатель {employer_id} не найден (404)")
                return None
            elif response.status_code == 400:
                self.logger.warning(f"Некорректный запрос для работодателя {employer_id} (400)")
                # Пробуем альтернативный endpoint
                return self._get_employer_alternative(employer_id)
            elif response.status_code != 200:
                self.logger.warning(f"API вернул статус {response.status_code} для работодателя {employer_id}")
                return None

            data = response.json()
            self.logger.info(f"Получены данные работодателя: {data.get('name', 'Unknown')}")
            return data

        except requests.RequestException as e:
            self.logger.error(f"Ошибка получения работодателя {employer_id}: {e}")
            return None

    def _get_employer_alternative(self, employer_id: int) -> Optional[Dict[str, Any]]:
        """
        Альтернативный способ получения данных работодателя через поиск

        Args:
            employer_id: ID работодателя

        Returns:
            Словарь с информацией о работодателе или None
        """
        url = f"{self.BASE_URL}employers"
        params = {
            'id': employer_id,
            'only_with_vacancies': True
        }

        try:
            response = self.session.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('items'):
                    employer_data = data['items'][0]
                    self.logger.info(
                        f"Получены данные работодателя через поиск: {employer_data.get('name', 'Unknown')}")
                    return employer_data
            return None
        except requests.RequestException as e:
            self.logger.error(f"Ошибка альтернативного поиска работодателя {employer_id}: {e}")
            return None

    def get_employer_vacancies(self, employer_id: int, page: int = 0, per_page: int = 50) -> Optional[Dict[str, Any]]:
        """
        Получение вакансий работодателя

        Args:
            employer_id: ID работодателя
            page: Номер страницы
            per_page: Количество вакансий на странице

        Returns:
            Словарь с вакансиями или None
        """
        url = f"{self.BASE_URL}vacancies"
        params = {
            'employer_id': employer_id,
            'page': page,
            'per_page': per_page,
            'only_with_salary': True,
            'area': 1,  # Москва
            'order_by': 'publication_time'
        }

        try:
            response = self.session.get(url, params=params, timeout=10)

            if response.status_code == 400:
                self.logger.warning(f"Некорректный запрос для вакансий работодателя {employer_id}")
                return None
            elif response.status_code != 200:
                self.logger.warning(f"API вернул статус {response.status_code} для вакансий работодателя {employer_id}")
                return None

            return response.json()

        except requests.RequestException as e:
            self.logger.error(f"Ошибка получения вакансий работодателя {employer_id}: {e}")
            return None

    def get_all_employer_vacancies(self, employer_id: int, max_vacancies: int = 100) -> List[Dict[str, Any]]:
        """
        Получение всех вакансий работодателя

        Args:
            employer_id: ID работодателя
            max_vacancies: Максимальное количество вакансий для сбора

        Returns:
            Список всех вакансий работодателя
        """
        vacancies = []
        page = 0

        while len(vacancies) < max_vacancies:
            data = self.get_employer_vacancies(employer_id, page)
            if not data:
                break

            items = data.get('items', [])
            if not items:
                break

            vacancies.extend(items)

            # Проверяем, есть ли следующая страница
            pages = data.get('pages', 1)
            if page >= pages - 1:
                break

            page += 1

            # Задержка для соблюдения лимитов API
            time.sleep(0.2)

            # Логируем прогресс
            if page % 3 == 0:
                self.logger.info(f"Обработано страниц: {page}, вакансий: {len(vacancies)}")

        self.logger.info(f"Собрано вакансий для работодателя {employer_id}: {len(vacancies)}")
        return vacancies[:max_vacancies]


# Обновленный список компаний с актуальными ID
EMPLOYER_IDS = [
    1740,  # Яндекс
    3529,  # Сбер
    78638,  # Тинькофф
    2748,  # Ростелеком
    2180,  # Ozon (исправленный ID)
    1057,  # Лаборатория Касперского
    3776,  # МТС
    39305,  # Газпром нефть
    64174,  # 2ГИС
    15478,  # VK
    4181,  # МегаФон
    3127,  # Альфа-Банк
    80,  # СберТех (альтернативный ID)
    49357,  # Билайн
    8620  # Райффайзенбанк (альтернативный ID)
]

# Альтернативный список известных компаний (если основные не работают)
ALTERNATIVE_EMPLOYER_IDS = [
    1455,  # Х5 Group
    1122462,  # Яндекс.Маркет
    87021,  # Lamoda
    78638,  # Тинькофф
    64174,  # 2ГИС
    733,  # Авито
    1942330,  # Delivery Club
    238194,  # Dodo Brands
    931,  # Касперский
    157,  # М.Видео-Эльдорадо
    229,  # РЖД
    1473866,  # СберМаркет
    6093775,  # СберЛогистика
    669,  # Уралсиб
    907345  # Ozon Holdings
]