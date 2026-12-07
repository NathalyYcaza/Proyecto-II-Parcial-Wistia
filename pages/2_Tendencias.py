# Página: Tendencias en el tiempo
# Filtro: año

import streamlit as st
from db import consultar, opciones, valor
from estilo import titulo, tarjeta, grafico_barras, grafico_linea, ver_datos, nombre_archivo, sin_datos

titulo("Tendencias", "Reproducciones", "en el tiempo",
       "Cómo cambian las vistas por mes, por día de la semana y por hora.")

anio = st.selectbox("Año", opciones("SELECT * FROM fn_anios()"))
parametros = [valor(anio)]

por_mes = consultar("SELECT * FROM fn_tendencia_mes(%s)", parametros)
if por_mes.empty:
    sin_datos({"Año": anio})

kpis = consultar("SELECT * FROM fn_tendencia_kpis(%s)", parametros)
k1, k2, k3 = st.columns(3)
k1.metric("Reproducciones", f"{kpis['reproducciones'][0]:,}")
k2.metric("Promedio por mes", f"{int(kpis['promedio_mes'][0]):,}")
k3.metric("Mejor mes", kpis["mejor_mes"][0])

st.write("")
with tarjeta("Analytics", "Reproducciones por mes", "verde"):
    grafico_linea(por_mes, "mes", "reproducciones", "azul")
    ver_datos(por_mes, nombre_archivo("tendencia_por_mes", anio))

por_dia = consultar("SELECT * FROM fn_tendencia_dia(%s)", parametros)
por_franja = consultar("SELECT * FROM fn_tendencia_franja(%s)", parametros)

col1, col2 = st.columns(2)
with col1:
    with tarjeta("Semana", "Por día de la semana", "lila"):
        grafico_barras(por_dia, "dia", "reproducciones", "lila")
        ver_datos(por_dia, nombre_archivo("tendencia_por_dia", anio))
with col2:
    with tarjeta("Horario", "Por franja horaria", "rosa"):
        grafico_barras(por_franja, "franja", "reproducciones", "rosa")
        ver_datos(por_franja, nombre_archivo("tendencia_por_franja", anio))