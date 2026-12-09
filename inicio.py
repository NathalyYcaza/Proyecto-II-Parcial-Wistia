import streamlit as st
from estilo import aplicar_estilo

st.set_page_config(page_title="Wistia Dashboard", layout="wide")
aplicar_estilo()

menu = st.navigation({
    "General": [
        st.Page("pages/0_Resumen.py", title="Resumen", default=True),
    ],
    "Contenido": [
        st.Page("pages/1_Top_videos.py", title="Top videos"),
        st.Page("pages/2_Tendencias.py", title="Tendencias"),
    ],
    "Audiencia": [
        st.Page("pages/3_Paises.py", title="Países"),
        st.Page("pages/4_Dispositivos.py", title="Dispositivos"),
        st.Page("pages/6_Engagement.py", title="Engagement"),
    ],
    "Clientes": [
        st.Page("pages/5_Cuentas.py", title="Cuentas"),
    ],
})

st.sidebar.caption("Proyecto II Parcial · Base de Datos II · UEES")
menu.run()