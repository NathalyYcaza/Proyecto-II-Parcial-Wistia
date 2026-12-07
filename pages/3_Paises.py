import streamlit as st
from db import consultar, opciones, valor
from estilo import titulo, tarjeta, grafico_barras, metrica_texto

titulo("Audiencia", "¿Desde dónde", "nos ven?",
       "Reproducciones por zona y por país.")

col1, col2 = st.columns(2)
anio = col1.selectbox("Año", opciones("SELECT * FROM fn_anios()"))
zona = col2.selectbox("Zona", opciones("SELECT * FROM fn_zonas()", "Todas"))
parametros = [valor(anio), valor(zona)]

kpis = consultar("SELECT * FROM fn_paises_kpis(%s, %s)", parametros)
paises = consultar("SELECT * FROM fn_paises(%s, %s)", parametros)

if paises.empty:
    st.warning("No hay datos para los filtros elegidos.")
    st.stop()

k1, k2, k3 = st.columns(3)
k1.metric("Países", f"{kpis['paises'][0]}")
k2.metric("Reproducciones", f"{kpis['reproducciones'][0]:,}")
metrica_texto(k3, "País con más vistas", kpis["pais_top"][0])

st.write("")
with tarjeta("Mapa de audiencia", "Top 10 países", "azul"):
    grafico_barras(paises.head(10), "pais", "reproducciones", "azul", horizontal=True, alto=400)

with tarjeta("Detalle", "Todos los países", "lila"):
    st.dataframe(paises, hide_index=True, column_config={
        "puesto": "#", "pais": "País", "zona": "Zona", "reproducciones": "Reproducciones",
        "visitantes": "Visitantes", "conversiones": "Conversiones"})