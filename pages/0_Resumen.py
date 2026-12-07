import streamlit as st
from db import consultar
from estilo import titulo, tarjeta, grafico_barras, ver_datos, sin_datos

titulo("Video Data Warehouse", "Wistia", "Dashboard",
       "Resumen general de todas las reproducciones guardadas en el DW.")

# si no se puede conectar, consultar() muestra el mensaje y detiene la pagina
kpis = consultar("SELECT * FROM fn_resumen_kpis()")
if kpis["reproducciones"][0] == 0:
    sin_datos()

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
