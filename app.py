# ============================================================
# Dashboard: Calidad del aire en Colombia - PM10 (24 horas)
# Fuente de datos: IDEAM / datos.gov.co (Tarea 3, EDA)
# Autora: Angie Lorena Bernal Bohórquez - UNAD - Grupo 23
# ============================================================
import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ---------- Configuración general de la página ----------
st.set_page_config(
    page_title="Calidad del aire en Colombia - PM10",
    page_icon="🌫️",
    layout="wide",
)

# Ruta del archivo de datos (funciona igual en local y en Streamlit Cloud)
RUTA_DATOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pm10_24h.csv")

# Niveles de PM10 (mismos cortes de la Tarea 3, Parte 2)
CORTES = [0, 15, 30, 50, np.inf]
NIVELES = ["Bajo (≤ 15)", "Moderado (15-30)", "Alto (30-50)", "Muy alto (> 50)"]
COLORES_NIVEL = dict(zip(NIVELES, ["#2a9d8f", "#e9c46a", "#f4a261", "#e76f51"]))


# ---------- Carga de datos y cálculos globales en caché ----------
@st.cache_data  # guarda los datos en memoria para que la app no los recargue cada vez
def cargar_datos():
    df = pd.read_csv(RUTA_DATOS)
    # Se estandarizan los textos para que espacios accidentales no dividan categorías
    df["tipo_de_estaci_n"] = df["tipo_de_estaci_n"].fillna("Sin dato").astype(str).str.strip()
    df["tipo_de_estaci_n"] = df["tipo_de_estaci_n"].replace({"": "Sin dato"})
    df["nivel_pm10"] = pd.cut(df["promedio"], bins=CORTES, labels=NIVELES, include_lowest=True)
    return df


@st.cache_data  # la prueba usa todos los datos, así que no cambia con los filtros
def calcular_prueba_estaciones(df_base):
    fijas = df_base.loc[df_base["tipo_de_estaci_n"] == "Fija", "promedio"].dropna()
    indicativas = df_base.loc[df_base["tipo_de_estaci_n"] == "Indicativa", "promedio"].dropna()
    # Validación: la prueba necesita al menos 2 datos por grupo
    if len(fijas) < 2 or len(indicativas) < 2:
        return None
    t_stat, p_valor = stats.ttest_ind(fijas, indicativas, equal_var=False)
    return {
        "n_fijas": int(len(fijas)),
        "n_indicativas": int(len(indicativas)),
        "media_fijas": float(fijas.mean()),
        "media_indicativas": float(indicativas.mean()),
        "diferencia": float(fijas.mean() - indicativas.mean()),
        "t_stat": float(t_stat),
        "p_valor": float(p_valor),
    }


df = cargar_datos()
resultado_ttest = calcular_prueba_estaciones(df)


# ---------- Funciones que dibujan los gráficos ----------
# Cada función recibe una tabla (ya filtrada o completa) y devuelve una figura.
def grafico_tendencia(datos):
    por_anio = datos.groupby("a_o")["promedio"].agg(["mean", "median"])
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(por_anio.index, por_anio["mean"], marker="o", label="Promedio del año")
    ax.plot(por_anio.index, por_anio["median"], marker="s", linestyle=":", label="Valor típico (mediana)")
    ax.axhline(50, color="#d9534f", linestyle="--", linewidth=1.1, label="Umbral de referencia (50 µg/m³)")
    ax.set_title("¿Cómo ha cambiado la contaminación por PM10 con los años?")
    ax.set_xlabel("Año")
    ax.set_ylabel("PM10 (µg/m³)")
    ax.legend()
    ax.grid(alpha=0.3)
    return fig


def grafico_cajas(datos):
    datos = datos[datos["tipo_de_estaci_n"].isin(["Fija", "Indicativa"])]
    if datos.empty:
        return None
    fig, ax = plt.subplots(figsize=(6, 4.5))
    sns.boxplot(data=datos, x="tipo_de_estaci_n", y="promedio",
                hue="tipo_de_estaci_n", palette="Set2", legend=False, ax=ax)
    ax.set_title("PM10 según el tipo de estación (Fija vs. Indicativa)")
    ax.set_xlabel("Tipo de estación (no incluye 'Sin dato')")
    ax.set_ylabel("PM10 promedio (µg/m³)")
    ax.grid(axis="y", alpha=0.3)
    return fig


def grafico_niveles(datos):
    conteo = datos["nivel_pm10"].value_counts().reindex(NIVELES)
    conteo = conteo[conteo > 0]
    fig, ax = plt.subplots(figsize=(6, 4.5))
    ax.pie(conteo.values, labels=conteo.index, autopct="%1.1f%%", startangle=90,
           counterclock=False, colors=[COLORES_NIVEL[n] for n in conteo.index],
           wedgeprops={"edgecolor": "white"})
    ax.set_title("¿Qué tan contaminadas están las mediciones? (% de registros)")
    return fig


def grafico_departamentos(datos):
    top = datos["nombre_del_departamento"].value_counts().head(10).index
    sub = datos[datos["nombre_del_departamento"].isin(top)]
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(data=sub, y="nombre_del_departamento", x="promedio", hue="tipo_de_estaci_n",
                order=list(top), errorbar=None, palette="Set2", ax=ax)
    ax.axvline(datos["promedio"].mean(), color="gray", linestyle="--", label="Promedio general")
    ax.set_title("PM10 por departamento y tipo de estación (10 con más mediciones)")
    ax.set_xlabel("PM10 promedio (µg/m³)")
    ax.set_ylabel("Departamento")
    ax.legend(title="Tipo de estación")
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def mostrar(fig):
    """Muestra una figura en la app (o un aviso si no hay datos para dibujarla)."""
    if fig is None:
        st.info("No hay datos suficientes con los filtros elegidos.")
    else:
        st.pyplot(fig)
        plt.close(fig)


# ---------- Título ----------
st.title("🌫️ Calidad del aire en Colombia: material particulado PM10")
st.markdown(
    "Análisis de las mediciones de **PM10** (partículas muy pequeñas que se respiran) "
    "tomadas por el **IDEAM** en estaciones de todo el país. "
    "Usa los **filtros de la izquierda** para explorar los datos."
)

# ---------- Sidebar: filtros ----------
with st.sidebar:
    st.header("Filtros")

    deptos = sorted(df["nombre_del_departamento"].unique())
    sel_deptos = st.multiselect("Departamento", deptos, default=deptos)

    tipos = sorted(df["tipo_de_estaci_n"].unique())
    sel_tipos = st.multiselect(
        "Tipo de estación", tipos, default=tipos,
        help="Fija: mide de forma permanente. Indicativa: mide durante periodos más cortos.",
    )

    anio_min, anio_max = int(df["a_o"].min()), int(df["a_o"].max())
    rango_anios = st.slider("Años", anio_min, anio_max, (anio_min, anio_max))

    pm_min, pm_max = int(np.floor(df["promedio"].min())), int(np.ceil(df["promedio"].max()))
    rango_pm = st.slider("Concentración promedio de PM10 (µg/m³)", pm_min, pm_max, (pm_min, pm_max))

# ---------- Aplicar los filtros ----------
df_f = df[
    df["nombre_del_departamento"].isin(sel_deptos)
    & df["tipo_de_estaci_n"].isin(sel_tipos)
    & df["a_o"].between(rango_anios[0], rango_anios[1])
    & df["promedio"].between(rango_pm[0], rango_pm[1])
]

if df_f.empty:
    st.warning("Con estos filtros no hay registros. Amplía la selección en el panel de la izquierda.")
    st.stop()

# ---------- Secciones (pestañas) ----------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📋 Exploración de datos", "📊 Visualizaciones", "🧪 Validación estadística", "📝 Hallazgos"]
)

# ===== 1. Exploración de datos =====
with tab1:
    st.header("Exploración de datos")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Registros", f"{len(df_f):,}".replace(",", "."))
    c2.metric("PM10 promedio", f"{df_f['promedio'].mean():.1f} µg/m³")
    desv = df_f["promedio"].std()
    c3.metric("Desviación estándar", "—" if pd.isna(desv) else f"{desv:.1f} µg/m³",
              help="Indica qué tanto se alejan los valores del promedio. Más alta = valores más dispersos.")
    c4.metric("Estaciones distintas", df_f["estaci_n"].nunique())

    st.subheader("Tabla de datos filtrados")
    tabla = df_f[["estaci_n", "nombre_del_departamento", "tipo_de_estaci_n", "a_o",
                  "promedio", "percentil_98", "nivel_pm10"]].rename(columns={
        "estaci_n": "Estación", "nombre_del_departamento": "Departamento",
        "tipo_de_estaci_n": "Tipo de estación", "a_o": "Año",
        "promedio": "PM10 promedio (µg/m³)", "percentil_98": "Picos de PM10 (µg/m³)",
        "nivel_pm10": "Nivel",
    })
    st.dataframe(tabla, hide_index=True, use_container_width=True)

# ===== 2. Visualizaciones =====
with tab2:
    st.header("Visualizaciones")
    st.caption("Todos los gráficos se actualizan con los filtros de la izquierda. "
               "La línea roja punteada del gráfico de tendencia es un umbral de referencia (50 µg/m³).")
    col_a, col_b = st.columns(2)
    with col_a:
        mostrar(grafico_tendencia(df_f))
    with col_b:
        mostrar(grafico_cajas(df_f))
    col_c, col_d = st.columns(2)
    with col_c:
        mostrar(grafico_niveles(df_f))
    with col_d:
        mostrar(grafico_departamentos(df_f))

# ===== 3. Validación estadística =====
with tab3:
    st.header("Validación estadística")
    st.markdown(
        "**Pregunta:** ¿las estaciones fijas y las indicativas registran, en promedio, "
        "el mismo nivel de PM10? Para responderla se comparan los dos grupos con una "
        "*prueba t* (la misma de la Tarea 3), que revisa si la diferencia es mayor que la "
        "variación normal entre mediciones. Se calcula con **todos** los datos, sin filtros, "
        "para que la comparación sea representativa y no cambie al mover los filtros."
    )

    if resultado_ttest is None:
        st.info("No hay suficientes registros en ambos tipos de estación para realizar la prueba.")
    else:
        n_f = resultado_ttest["n_fijas"]
        n_i = resultado_ttest["n_indicativas"]
        m_f = resultado_ttest["media_fijas"]
        m_i = resultado_ttest["media_indicativas"]
        diff = resultado_ttest["diferencia"]
        p_valor = resultado_ttest["p_valor"]

        m1, m2, m3 = st.columns(3)
        m1.metric("Estaciones fijas", f"{m_f:.1f} µg/m³", help=f"{n_f} registros")
        m2.metric("Estaciones indicativas", f"{m_i:.1f} µg/m³", help=f"{n_i} registros")
        m3.metric("Diferencia", f"{diff:.1f} µg/m³")

        if p_valor < 0.05:
            st.success(
                f"La diferencia entre los dos tipos de estación **no parece ser casualidad**: "
                f"en promedio, las estaciones fijas registran {diff:.1f} µg/m³ más. "
                "Esto no explica *por qué* ocurre (puede depender de dónde está cada estación)."
            )
        else:
            st.info("La diferencia entre los dos tipos de estación es pequeña y podría deberse al azar.")
        st.caption(f"Dato técnico para quien lo necesite: p = {p_valor:.2e} "
                   "(se considera significativo si es menor que 0,05).")

# ===== 4. Hallazgos =====
with tab4:
    st.header("Hallazgos: acerca del análisis")

    TXT_QUE_ANALICE = (
        "Analicé las mediciones de PM10, que son partículas pequeñas suspendidas en el aire. "
        "Las toman estaciones del IDEAM en distintos departamentos de Colombia, con promedios "
        "anuales por estación. Después de limpiar los datos (quité 13.938 registros repetidos) "
        "me quedé con 2.269 mediciones de 24 horas."
    )

    TXT_QUE_ENCONTRE = (
        "- El promedio general fue de 35,81 µg/m³, con una mediana de 33,6.\n"
        "- Las estaciones fijas midieron más contaminación (36,45) que las indicativas (30,96), y la diferencia no parece casualidad.\n"
        "- El promedio anual bajó de 40,51 a 26,69 entre el primer y el último año. Al mismo tiempo, las estaciones pasaron de 112 a 173."
    )

    TXT_QUE_SIGNIFICA = (
        "- La mayoría de las mediciones (48 %) está en nivel Alto y cerca del 14 % en Muy alto: el promedio del país (35,8) no es un nivel bajo.\n"
        "- Las estaciones fijas y las indicativas no son directamente comparables, porque pueden estar en lugares distintos y no medir lo mismo.\n"
        "- La mejora aparente puede deberse en parte a que se sumaron estaciones nuevas, no solo a que el aire esté más limpio."
    )

    TXT_QUE_RECOMIENDO = (
        "- Revisar con más atención las estaciones y departamentos con niveles Alto y Muy alto, que son más del 60 % de las mediciones.\n"
        "- Comparar la tendencia usando solo las estaciones que existen en todos los años, para saber si la mejora es real.\n"
        "- Comparar los promedios con la norma colombiana y con la guía de la OMS antes de decir que el aire es \"bueno\".\n"
        "- No sacar conclusiones sobre las causas con estos datos: solo muestran cuánto hay, no por qué."
    )

    TXT_CORRELACION = (
        "Con base en las 2.269 mediciones del IDEAM, en las estaciones donde el promedio anual de PM10 "
        "es alto, los días más contaminados del año también suelen ser muy altos. Esta relación es fuerte "
        "(0,72, en una escala donde 0 significa que no hay relación y 1 que los dos datos suben siempre "
        "juntos). Los datos muestran que ambos van de la mano, pero no explican por qué ni qué causa la "
        "contaminación. Para decidir dónde actuar primero, conviene revisar las estaciones con promedio "
        "más alto, porque en ellas es más probable que haya episodios críticos."
    )

    st.subheader("1. ¿Qué analicé?")
    st.write(TXT_QUE_ANALICE)
    st.subheader("2. ¿Qué encontré?")
    st.write(TXT_QUE_ENCONTRE)
    st.markdown("**¿Los promedios altos esconden picos altos?**")
    st.write(TXT_CORRELACION)

    # Dos gráficos que ilustran los hallazgos (con todos los datos, sin filtros)
    g1, g2 = st.columns(2)
    with g1:
        mostrar(grafico_tendencia(df))
    with g2:
        mostrar(grafico_cajas(df))

    st.subheader("3. ¿Qué significa?")
    st.write(TXT_QUE_SIGNIFICA)
    st.subheader("4. ¿Qué se recomendaría?")
    st.write(TXT_QUE_RECOMIENDO)

    st.divider()
    st.caption("Fuente: IDEAM, datos abiertos (datos.gov.co). Angie Lorena Bernal Bohórquez · "
               "Programación para el análisis de datos · UNAD · Grupo 23.")
