import streamlit as st
import pandas as pd
import joblib
import json

st.set_page_config(page_title="Прогноз отказов оборудования", layout="wide")

COLUMN_NAMES_RU = {
    "type": "Тип продукта (L/M/H)",
    "air_temp": "Температура воздуха, K",
    "process_temp": "Температура процесса, K",
    "rot_speed": "Скорость вращения, rpm",
    "torque": "Крутящий момент, Nm",
    "tool_wear": "Износ инструмента, min",
    "failure": "Отказ (0/1)",
}

@st.cache_resource
def load_model():
    return joblib.load("model.pkl")

@st.cache_data
def load_data():
    url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00601/ai4i2020.csv"
    df = pd.read_csv(url)
    df.columns = [c.strip().lower().replace(' ', '_').replace('[', '').replace(']', '') for c in df.columns]
    df = df.rename(columns={
        'air_temperature_k': 'air_temp',
        'process_temperature_k': 'process_temp',
        'rotational_speed_rpm': 'rot_speed',
        'torque_nm': 'torque',
        'tool_wear_min': 'tool_wear',
        'machine_failure': 'failure'
    })
    return df[['type', 'air_temp', 'process_temp', 'rot_speed', 'torque', 'tool_wear', 'failure']]

model = load_model()
df = load_data()
metrics = json.load(open("metrics.json"))
imp = pd.read_csv("feature_importance.csv")

st.title("🔧 Прогнозирование отказов оборудования")
st.markdown("Приложение на основе RandomForest предсказывает вероятность отказа станка "
            "по параметрам его работы. Помогает планировать ремонт заранее и снижать простои.")

tab1, tab2 = st.tabs(["📊 Витрина данных", "🔮 Предсказание"])

with tab1:
    st.subheader("Фрагмент датасета")
    df_display = df.head(20).rename(columns=COLUMN_NAMES_RU)
    st.dataframe(df_display, width='stretch')
    st.caption(
        "Температуры указаны в Кельвинах (K): °C = K − 273,15. "
        "Тип продукта: L — Low, M — Medium, H — High (вариант качества)."
    )

    st.subheader("Распределение отказов")
    st.bar_chart(df['failure'].value_counts())

    st.subheader("Важность признаков")
    st.bar_chart(imp.set_index('feature')['importance'])

    st.subheader("Метрики модели на тестовой выборке")
    st.json(metrics)

with tab2:
    st.subheader("Введите параметры работы станка")

    col1, col2 = st.columns(2)
    with col1:
        type_label = st.selectbox("Тип станка", ["L", "M", "H"])
        air_temp = st.number_input("Температура воздуха, K", value=300.0, step=0.1)
        process_temp = st.number_input("Температура процесса, K", value=310.0, step=0.1)
    with col2:
        rot_speed = st.number_input("Скорость вращения, rpm", value=1500, step=10)
        torque = st.number_input("Крутящий момент, Nm", value=40.0, step=0.1)
        tool_wear = st.number_input("Износ инструмента, min", value=100, step=1)

    if st.button("Предсказать"):
        type_code = {"L": 0, "M": 1, "H": 2}[type_label]
        row = pd.DataFrame([[type_code, air_temp, process_temp,
                             rot_speed, torque, tool_wear]],
                           columns=['type', 'air_temp', 'process_temp',
                                    'rot_speed', 'torque', 'tool_wear'])
        proba = model.predict_proba(row)[0][1]
        pred = int(proba >= 0.5)

        st.metric("Вероятность отказа", f"{proba:.1%}")
        if pred == 1:
            st.error("⚠️ Высокий риск отказа — рекомендуется проверить оборудование.")
        else:
            st.success("✅ Риск отказа низкий — оборудование в норме.")