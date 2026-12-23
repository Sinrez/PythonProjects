# Прогнозирование отказов оборудования

Веб-приложение на основе машинного обучения (RandomForest) для прогнозирования
отказов промышленного оборудования. Решает управленческую задачу планирования
ремонтов и снижения простоев.

## Данные
Датасет AI4I 2020 Predictive Maintenance (UCI):
https://archive.ics.uci.edu/ml/machine-learning-databases/00601/ai4i2020.csv

Признаки: тип станка, температура воздуха, температура процесса,
скорость вращения, крутящий момент, износ инструмента.
Целевая переменная: отказ оборудования (0/1).

## Модель
RandomForestClassifier (scikit-learn), 100 деревьев, max_depth=10,
class_weight='balanced'.

## Метрики
См. `metrics.json` (accuracy, precision, recall, F1, ROC-AUC).

## Требования
- Python 3.14 (проверено на 3.14.4)
- pip 26.0.1

## Запуск

1. Установите зависимости:
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
streamlit run app.py

2. Запустите приложение:
streamlit run app.py

3. Откройте http://localhost:8501

## Структура
- `notebook.ipynb` — анализ данных, обучение и оценка модели
- `app.py` — Streamlit-приложение (витрина + предсказание)
- `model.pkl` — обученная модель
- `metrics.json`, `feature_importance.csv` — артефакты