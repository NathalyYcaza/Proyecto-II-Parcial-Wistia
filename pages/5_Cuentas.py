import streamlit as st
from db import consultar, opciones, valor
from estilo import titulo, tarjeta, grafico_barras, metrica_texto

titulo("Clientes", "Cuentas", "más activas",
       "Los clientes de Wistia cuyos videos tienen más reproducciones.")

col1, col2 = st.columns(2)
anio = col1.selectbox("Año", opciones("SELECT * FROM fn_anios()"))
segmento = col2.selectbox("Segmento", opciones("SELECT * FROM fn_segmentos()"))
parametros = [valor(anio), valor(segmento)]

por_segmento = consultar("SELECT * FROM fn_cuentas_segmento(%s, %s)", parametros)
top = consultar("SELECT * FROM fn_top_cuentas(%s, %s)", parametros)

if top.empty:
    st.warning("No hay datos para los filtros elegidos.")
    st.stop()

k1, k2, k3 = st.columns([2, 1, 1])
metrica_texto(k1, "Cuenta #1", top["cuenta"][0])
k2.metric("Reproducciones de la #1", f"{top['reproducciones'][0]:,}")
k3.metric("Segmento con más vistas", por_segmento["segmento"][0])

st.write("")
col1, col2 = st.columns([1, 2])
with col1:
    with tarjeta("Segmentos", "Por segmento", "rosa"):
        grafico_barras(por_segmento, "segmento", "reproducciones", "rosa", horizontal=True, alto=400)
with col2:
    with tarjeta("Ranking", "Top 10 cuentas", "azul"):
        grafico_barras(top, "cuenta", "reproducciones", "azul", horizontal=True, alto=400)

with tarjeta("Detalle", "Datos de cada cuenta", "lila"):
    st.dataframe(top, hide_index=True, column_config={
        "puesto": "#", "cuenta": "Cuenta", "segmento": "Segmento",
        "reproducciones": "Reproducciones", "horas_vistas": "Horas vistas",
        "conversiones": "Conversiones"})