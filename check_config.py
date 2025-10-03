#!/usr/bin/env python3
"""
Проверка конфигурационного файла
"""

import os


def check_config_file():
    """Проверка файла конфигурации"""
    config_path = 'config/database.ini'

    if not os.path.exists(config_path):
        print("❌ Файл config/database.ini не существует")
        return False

    print(f"✅ Файл существует: {config_path}")

    # Проверяем размер файла
    file_size = os.path.getsize(config_path)
    print(f"📏 Размер файла: {file_size} байт")

    # Читаем файл в разных кодировках
    encodings = ['utf-8', 'utf-16', 'cp1251', 'latin-1']

    for encoding in encodings:
        try:
            with open(config_path, 'r', encoding=encoding) as f:
                content = f.read()
            print(f"✅ Успешно прочитан в кодировке {encoding}")
            print(f"📄 Содержимое ({encoding}):")
            print("--- НАЧАЛО ФАЙЛА ---")
            print(repr(content[:200]))  # Показываем первые 200 символов
            print("--- КОНЕЦ ФАЙЛА ---")
            break
        except UnicodeDecodeError as e:
            print(f"❌ Ошибка чтения в кодировке {encoding}: {e}")
        except Exception as e:
            print(f"❌ Другая ошибка с кодировкой {encoding}: {e}")

    return True


def create_correct_config():
    """Создание правильного конфигурационного файла"""
    config_content = """[postgresql]
host=localhost
database=hh_vacancies
user=postgres
password=your_password
port=5432
"""

    # Создаем папку config если не существует
    os.makedirs('config', exist_ok=True)

    # Записываем файл с правильной кодировкой
    with open('config/database.ini', 'w', encoding='utf-8') as f:
        f.write(config_content)

    print("✅ Создан новый config/database.ini с кодировкой UTF-8")

    # Проверяем созданный файл
    with open('config/database.ini', 'r', encoding='utf-8') as f:
        content = f.read()
        print("📄 Содержимое нового файла:")
        print(content)


if __name__ == "__main__":
    print("=" * 50)
    print("ПРОВЕРКА КОНФИГУРАЦИОННОГО ФАЙЛА")
    print("=" * 50)

    if not check_config_file():
        print("\n🔄 Создаем новый правильный файл...")
        create_correct_config()