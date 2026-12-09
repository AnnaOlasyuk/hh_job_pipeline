import pytest
import pandas as pd
from src.transform import transform_hh_data  # Импортируем функцию

def test_transform_hh_data_with_valid_data(tmp_path):
    """Тест проверяет, что функция правильно обрабатывает валидные данные."""
    
    # 1. Создаем временный JSON-файл с тестовыми данными
    test_json = tmp_path / "test_vacancies.json"
    test_data = [
        {
            "id": "1",
            "name": "Data Engineer",
            "employer": {"name": "Ozon"},
            "area": {"name": "Москва"},
            "salary": {"from": 100000, "to": 200000, "currency": "RUR"},
            "published_at": "2026-01-01T12:00:00+0300",
            "experience": {"name": "От 1 года до 3 лет"}
        },
        {
            "id": "2",
            "name": "Senior Data Engineer",
            "employer": {"name": "Yandex"},
            "area": {"name": "СПб"},
            "salary": None,
            "published_at": "2026-01-02T12:00:00+0300",
            "experience": {"name": "Более 6 лет"}
        }
    ]
    
    with open(test_json, 'w', encoding='utf-8') as f:
        import json
        json.dump(test_data, f, ensure_ascii=False)

    # 2. Вызываем функцию
    result_file = transform_hh_data(str(test_json))

    # 3. Проверяем, что CSV создался и в нем правильные данные
    assert result_file is not None
    df = pd.read_csv(result_file)
    
    assert len(df) == 2
    assert df.iloc[0]["name"] == "Data Engineer"
    assert df.iloc[0]["company"] == "Ozon"
    assert df.iloc[0]["salary_from"] == 100000