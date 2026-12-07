import streamlit as st
from db import consultar, opciones, valor
from estilo import titulo, tarjeta, grafico_barras, ver_datos, nombre_archivo, sin_datos

titulo("Audiencia", "¿Con qué", "dispositivo?",
       "Reproducciones por tipo de dispositivo, sistema y navegador.")

anio = st.selectbox("Año", opciones("SELECT * FROM fn_anios()"))
parametros = [valor(anio)]

tipos = consultar("SELECT * FROM fn_dispositivo_tipo(%s)", parametros)
plataformas = consultar("SELECT * FROM fn_dispositivo_plataforma(%s)", parametros)
navegadores = consultar("SELECT * FROM fn_dispositivo_navegador(%s)", parametros)
if tipos.empty:
    sin_datos({"Año": anio})

# Un KPI por cada tipo (Escritorio, Movil) + el navegador más usado
columnas = st.columns(len(tipos) + 1)
for i in range(len(tipos)):
    columnas[i].metric(f"{tipos['tipo'][i]} · {tipos['reproducciones'][i]:,} reproducciones",
                       f"{tipos['porcentaje'][i]} %")
columnas[-1].metric("Navegador más usado", navegadores["navegador"][0])

st.write("")
col1, col2 = st.columns(2)
with col1:
    with tarjeta("Sistemas", "Por plataforma", "azul"):
        grafico_barras(plataformas, "plataforma", "reproducciones", "azul")
        ver_datos(plataformas, nombre_archivo("plataformas", anio))
with col2:
    with tarjeta("Navegadores", "Por navegador", "lila"):
        grafico_barras(navegadores, "navegador", "reproducciones", "lila", horizontal=True)
        ver_datos(navegadores, nombre_archivo("navegadores", anio))