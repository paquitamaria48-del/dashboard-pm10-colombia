# 🌫️ Calidad del aire en Colombia: dashboard de PM10

[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dashboard-pm10-colombia-hewycju4ts2p2uodlvihrz.streamlit.app/)

## Descripción del proyecto
Este proyecto muestra, en un dashboard interactivo, el análisis que hice en la Tarea 3 sobre la calidad del aire en Colombia. El objetivo es que cualquier persona, sin conocimientos técnicos, pueda explorar los datos, ver gráficos y entender qué dicen.

Usé el dataset **Calidad del Aire en Colombia (Promedio Anual)**, publicado por el IDEAM en datos abiertos (datos.gov.co). Tiene mediciones de estaciones de monitoreo en distintos departamentos, con ubicación geográfica y datos por año. Lo elegí porque la calidad del aire afecta la salud de las personas y porque sus datos permiten comparar lugares y ver cambios en el tiempo.

Me concentré en **PM10** (partículas muy pequeñas que se respiran) con mediciones de 24 horas. Después de limpiar los datos (quité 13.938 registros repetidos) quedaron 2.269 mediciones. El dashboard tiene cuatro secciones: exploración de datos, visualizaciones, validación estadística y hallazgos. Los filtros de la izquierda permiten elegir departamento, tipo de estación, años y nivel de concentración.

## Captura del dashboard
![Captura del dashboard](captura_dashboard.png)

## Dashboard publicado
👉 [Abrir el dashboard en Streamlit Community Cloud](https://dashboard-pm10-colombia-hewycju4ts2p2uodlvihrz.streamlit.app/)

## Hallazgos principales
- El promedio general de PM10 fue de 35,81 µg/m³ (mediana 33,6). El 48 % de las mediciones está en nivel Alto y cerca del 14 % en Muy alto.
- Las estaciones fijas midieron más contaminación (36,45) que las indicativas (30,96), y la diferencia no parece casualidad. Esto no explica por qué ocurre.
- El promedio anual bajó de 40,51 a 26,69 entre el primer y el último año, pero el número de estaciones también creció de 112 a 173. La mejora puede deberse en parte a las estaciones nuevas.

## Cómo ejecutarlo en tu computador
1. Descarga o clona este repositorio.
2. Instala las librerías: `pip install -r requirements.txt`
3. Ejecuta: `streamlit run app.py`
4. Abre http://localhost:8501 en el navegador.

## Autora
Angie Lorena Bernal Bohórquez · Programación para el análisis de datos (203008069) · UNAD · Grupo 23 · 6 de diciembre de 2026

