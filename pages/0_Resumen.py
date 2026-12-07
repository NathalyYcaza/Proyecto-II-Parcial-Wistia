import streamlit as st
from db import consultar
from estilo import titulo, tarjeta, grafico_barras, ver_datos

titulo("Video Data Warehouse", "Wistia", "Dashboard",
       "Resumen general de todas las reproducciones guardadas en el DW.")

try:
    kpis = consultar("SELECT * FROM fn_resumen_kpis()")
except Exception as error:
    st.error("No se pudo conectar. Revisa .streamlit/secrets.toml y que hayas ejecutado sql/funciones_dashboard.sql")
    st.write(error)
    st.stop()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Reproducciones", f"{kpis['reproducciones'][0]:,}")
k2.metric("Horas vistas", f"{int(kpis['horas'][0]):,}")
k3.metric("Visitantes", f"{kpis['visitantes'][0]:,}")
k4.metric("Conversiones", f"{kpis['conversiones'][0]:,}")
k5.metric("Leads nuevos", f"{kpis['leads'][0]:,}")

st.write("")
por_anio = consultar("SELECT * FROM fn_resumen_por_anio()")

col1, col2 = st.columns(2)
with col1:
    with tarjeta("Crecimiento", "Reproducciones por año", "azul"):
        grafico_barras(por_anio, "anio", "reproducciones", "azul")
with col2:
    with tarjeta("Negocio", "Conversiones por año", "rosa"):
        grafico_barras(por_anio, "anio", "conversiones", "rosa")

ver_datos(por_anio, "resumen_por_anio.csv")