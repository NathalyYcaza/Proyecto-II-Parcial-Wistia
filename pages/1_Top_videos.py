# Página: Top 10 videos más vistos
# Filtros: año y tipo (Video / Audio)

import streamlit as st
from db import consultar, opciones, valor
from estilo import titulo, tarjeta, grafico_barras

titulo("Ranking de contenido", "Top 10 videos", "más vistos",
       "Los videos con más reproducciones según el año y el tipo elegido.")

# ---------- Filtros ----------
col1, col2 = st.columns(2)
anio = col1.selectbox("Año", opciones("SELECT * FROM fn_anios()"))
tipo = col2.selectbox("Tipo", opciones("SELECT * FROM fn_tipos_media()"))
parametros = [valor(anio), valor(tipo)]

# ---------- KPIs ----------
kpis = consultar("SELECT * FROM fn_top_videos_kpis(%s, %s)", parametros)

k1, k2, k3, k4 = st.columns(4)
k1.metric("Reproducciones", f"{kpis['reproducciones'][0]:,}")
k2.metric("Horas vistas", f"{int(kpis['horas'][0]):,}")
k3.metric("Reproducciones completas", f"{kpis['pct_completas'][0]} %")
k4.metric("Conversiones", f"{kpis['conversiones'][0]:,}")

# ---------- Top 10 ----------
top = consultar("SELECT * FROM fn_top_videos(%s, %s)", parametros)

if top.empty:
    st.warning("No hay datos para los filtros elegidos.")
    st.stop()

st.write("")
with tarjeta("Ranking", "Los 10 videos con más reproducciones", "lila"):
    grafico_barras(top, "video", "reproducciones", "lila", horizontal=True, alto=420)

with tarjeta("Detalle", "Datos de cada video", "azul"):
    st.dataframe(top, hide_index=True, column_config={
        "puesto": "#", "video": "Video", "tipo": "Tipo", "reproducciones": "Reproducciones",
        "horas_vistas": "Horas vistas", "pct_visto_promedio": "% visto promedio",
        "conversiones": "Conversiones"})