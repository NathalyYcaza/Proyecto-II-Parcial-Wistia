# Página: Engagement (cuándo y cuánto se ven los videos)
# Filtros: año y tipo (Video / Audio)
import streamlit as st
from db import consultar, opciones, valor
from estilo import (titulo, tarjeta, grafico_barras, grafico_calor,
                    ver_datos, nombre_archivo, sin_datos)
titulo("Engagement", "¿Cuándo y cuánto", "se ven los videos?",
       "A qué hora se ven más los videos y cómo influye su duración en cuánto se ven.")
col1, col2 = st.columns(2)
anio = col1.selectbox("Año", opciones("SELECT * FROM fn_anios()"))
tipo = col2.selectbox("Tipo", opciones("SELECT * FROM fn_tipos_media()"))
parametros = [valor(anio), valor(tipo)]

calor = consultar("SELECT * FROM fn_engagement_calor(%s, %s)", parametros)
if calor.empty:
    sin_datos({"Año": anio, "Tipo": tipo})

# kpis
kpis = consultar("SELECT * FROM fn_engagement_kpis(%s, %s)", parametros)
k1, k2, k3, k4 = st.columns(4)
k1.metric("% visto promedio", f"{kpis['pct_visto_promedio'][0]} %")
k2.metric("Reproducciones completas", f"{kpis['pct_completas'][0]} %")
k3.metric("Día con más vistas", kpis["mejor_dia"][0])
k4.metric("Hora pico", kpis["mejor_hora"][0])

# mapa de calor
st.write("")
with tarjeta("Horario", "Mapa de calor: reproducciones por día y hora", "verde"):
    grafico_calor(calor)
    ver_datos(calor[["dia", "etiqueta_hora", "reproducciones"]],
              nombre_archivo("mapa_calor_dia_hora", anio, tipo))
# duracion del video
duracion = consultar("SELECT * FROM fn_engagement_duracion(%s, %s)", parametros)
col1, col2 = st.columns(2)
with col1:
    with tarjeta("Duración", "% visto promedio según la duración", "azul"):
        grafico_barras(duracion, "duracion", "pct_visto_promedio", "azul")
with col2:
    with tarjeta("Retención", "% de vistas completas según la duración", "rosa"):
        grafico_barras(duracion, "duracion", "pct_completas", "rosa")

ver_datos(duracion, nombre_archivo("engagement_por_duracion", anio, tipo))

# Conclusión con los datos de la consulta (videos cortos vs videos de más de 15 min)
cortos = duracion[duracion["duracion"] == "1-5 min"]
largos = duracion[duracion["duracion"] == ">15 min"]
if not cortos.empty and not largos.empty:
    st.info(f"Los videos de **más de 15 minutos** se ven completos solo el "
            f"**{largos['pct_completas'].iloc[0]} %** de las veces, frente al "
            f"**{cortos['pct_completas'].iloc[0]} %** de los videos de 1 a 5 minutos.",
            icon=":material/lightbulb:")