#!/usr/bin/env python3
"""
Тестирование API hh.ru
"""

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from api import HHAPI, EMPLOYER_IDS, ALTERNATIVE_EMPLOYER_IDS


def test_api():
    """Тестирование API с разными компаниями"""
    print("=" * 60)
    print("ТЕСТИРОВАНИЕ API HH.RU")
    print("=" * 60)

    hh_api = HHAPI()

    # Тестируем основные ID
    print("\n🔍 ТЕСТИРУЕМ ОСНОВНЫЕ ID КОМПАНИЙ:")
    print("-" * 40)

    working_ids = []
    for employer_id in EMPLOYER_IDS:
        print(f"Проверяем ID {employer_id}...")
        employer_data = hh_api.get_employer(employer_id)
        if employer_data:
            name = employer_data.get('name', 'Unknown')
            print(f"✅ РАБОТАЕТ: {name}")
            working_ids.append(employer_id)
        else:
            print(f"❌ НЕ РАБОТАЕТ: {employer_id}")

    # Если мало рабочих, тестируем альтернативные
    if len(working_ids) < 5:
        print(f"\n🔍 МАЛО РАБОЧИХ ID ({len(working_ids)}), ТЕСТИРУЕМ АЛЬТЕРНАТИВНЫЕ:")
        print("-" * 50)

        for employer_id in ALTERNATIVE_EMPLOYER_IDS:
            if len(working_ids) >= 10:
                break
            if employer_id not in working_ids:
                print(f"Проверяем альтернативный ID {employer_id}...")
                employer_data = hh_api.get_employer(employer_id)
                if employer_data:
                    name = employer_data.get('name', 'Unknown')
                    print(f"✅ РАБОТАЕТ: {name}")
                    working_ids.append(employer_id)
                else:
                    print(f"❌ НЕ РАБОТАЕТ: {employer_id}")

    print(f"\n📊 ИТОГО: {len(working_ids)} рабочих ID из {len(EMPLOYER_IDS) + len(ALTERNATIVE_EMPLOYER_IDS)}")

    # Тестируем вакансии для первой рабочей компании
    if working_ids:
        print(f"\n🔍 ТЕСТИРУЕМ ВАКАНСИИ ДЛЯ КОМПАНИИ {working_ids[0]}:")
        print("-" * 40)

        vacancies = hh_api.get_all_employer_vacancies(working_ids[0], max_vacancies=5)
        print(f"Найдено вакансий: {len(vacancies)}")

        for i, vacancy in enumerate(vacancies[:3], 1):
            print(f"{i}. {vacancy.get('name')}")
            salary = vacancy.get('salary')
            if salary:
                print(f"   Зарплата: {salary.get('from')} - {salary.get('to')} {salary.get('currency')}")
            print(f"   Ссылка: {vacancy.get('alternate_url')}")
            print()

    return working_ids


if __name__ == "__main__":
    working_ids = test_api()

    if working_ids:
        print(f"🎉 API работает! Найдено {len(working_ids)} компаний.")
        print("\n🚀 Теперь можно запустить основной проект:")
        print("python run.py")
    else:
        print("❌ Не удалось найти рабочие компании через API.")
        print("\n💡 Возможные причины:")
        print("1. Проблемы с интернет-соединением")
        print("2. Изменения в API hh.ru")
        print("3. Временные ограничения доступа")