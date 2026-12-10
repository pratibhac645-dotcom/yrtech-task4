import pandas as pd
from pipeline import clean_data, transform_data

def sample():
    df = pd.DataFrame({'name': ['  pratibha ', 'Rakshita', 'Pratibha'], 'age': [22, None, 22], 'salary': [55000, 45000, 55000], 'city': ['belagavi', None, 'Belagavi'], 'email': ['a@test.com', 'b@test.com', 'a@test.com'], 'joining_date': ['2024-01-15', '2024-02-20', '2024-01-15']})
    cfg = {"missing_values": {"age": "median", "city": "mode", "name": "unknown"}, "type_conversions": {"age": "int", "salary": "float"}, "text_columns": ["name", "city"]}
    return df, cfg

def test_removes_duplicates():
    df, cfg = sample()
    assert len(clean_data(df, cfg)) == 2

def test_no_missing_age():
    df, cfg = sample()
    assert clean_data(df, cfg)['age'].isnull().sum() == 0

def test_text_clean():
    df, cfg = sample()
    assert 'Pratibha' in clean_data(df, cfg)['name'].values

def test_transform():
    df, cfg = sample()
    t = transform_data(clean_data(df, cfg))
    assert 'age_group' in t.columns and 'salary_category' in t.columns

def test_invalid_age():
    df = pd.DataFrame({'name': ['Test'], 'age': [150], 'salary': [50000], 'city': ['Belagavi'], 'email': ['t@test.com']})
    cfg = {"missing_values": {}, "type_conversions": {"age": "int"}, "text_columns": []}
    assert len(clean_data(df, cfg)) == 0