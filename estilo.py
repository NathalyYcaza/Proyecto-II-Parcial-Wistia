import mimetypes
import re
import textwrap
import altair as alt
import pandas as pd
import streamlit as st
# Nombres que se muestran al usuario para cada columna que devuelven las
NOMBRES = {
    "puesto": "Puesto",
    "anio": "Año",
    "mes": "Mes",
    "dia": "Día",
    "franja": "Franja horaria",
    "video": "Video",
    "tipo": "Tipo",
    "pais": "País",
    "zona": "Zona",
    "plataforma": "Plataforma",
    "navegador": "Navegador",
    "cuenta": "Cuenta",
    "segmento": "Segmento",
    "reproducciones": "Reproducciones",
    "conversiones": "Conversiones",
    "visitantes": "Visitantes",
    "horas_vistas": "Horas vistas",
    "pct_visto_promedio": "% visto promedio",
    "porcentaje": "% del total",
    "duracion": "Duración",
    "etiqueta_hora": "Hora",
    "pct_completas": "% completas",
}
def nombre_columna(columna):
    return NOMBRES.get(columna, columna.replace("_", " ").capitalize())

def _tooltips(datos):
    """Tooltip con nombres en español y numeros con formato (1,234 o 36.7)."""
    lista = []
    for columna in datos.columns:
        if columna == "etiqueta":          # columna auxiliar del ranking
            continue
        if pd.api.types.is_integer_dtype(datos[columna]):
            lista.append(alt.Tooltip(columna, title=nombre_columna(columna), format=","))
        elif pd.api.types.is_float_dtype(datos[columna]):
            lista.append(alt.Tooltip(columna, title=nombre_columna(columna), format=",.1f"))
        else:
            lista.append(alt.Tooltip(columna, title=nombre_columna(columna)))
    return lista

# En algunos Windows el registro dice que los .js son "text/plain" y el
# navegador no carga las tablas ni el boton de descarga. Esto lo corrige.
mimetypes.add_type("application/javascript", ".js")

# Columnas con nombres largos: en las tablas se muestran más anchas
COLUMNAS_TEXTO_LARGO = ("video", "cuenta", "pais")


def nombre_archivo(base, *filtros):
    """top_videos + (2025, 'Video') -> 'top_videos_2025_video.csv'.
    Los filtros 'Todos'/'Todas' no se agregan al nombre."""
    partes = [base] + [str(f) for f in filtros if f not in (None, "Todos", "Todas")]
    texto = "_".join(partes).lower()
    return re.sub(r"[^a-z0-9áéíóúñ_]+", "_", texto) + ".csv"


def _csv(datos):
    """CSV estandar: separado por comas, decimales con punto (igual que en la
    app) y codificacion utf-8-sig para que Excel muestre bien las tildes."""
    tabla = datos.rename(columns=nombre_columna)
    return tabla.to_csv(index=False).encode("utf-8-sig")


def boton_csv(datos, archivo):
    st.download_button("Descargar CSV", _csv(datos), file_name=archivo, mime="text/csv",
                       icon=":material/download:", key="csv_" + archivo, on_click="ignore")


def tabla(datos, archivo, alto="auto"):
    """Tabla de resultados con los nombres de columna en español
    y el boton para descargarla como reporte CSV."""
    configuracion = {}
    for columna in datos.columns:
        titulo_columna = nombre_columna(columna)
        if columna in COLUMNAS_TEXTO_LARGO:
            configuracion[columna] = st.column_config.TextColumn(titulo_columna, width="large")
        elif pd.api.types.is_float_dtype(datos[columna]):
            configuracion[columna] = st.column_config.NumberColumn(titulo_columna, format="%.1f")
        else:
            configuracion[columna] = titulo_columna
    st.dataframe(datos, hide_index=True, column_config=configuracion, height=alto)
    boton_csv(datos, archivo)


def sin_datos(filtros=None):
    """Mensaje cuando la consulta no devuelve filas. Dice que filtros se usaron
    y que hacer. Despues detiene la pagina (no se dibujan graficos vacios).
    filtros: diccionario como {"Año": anio, "Tipo": tipo}."""
    elegidos = [f"{nombre}: {valor}" for nombre, valor in (filtros or {}).items()
                if valor not in (None, "Todos", "Todas")]
    if elegidos:
        st.info(f"No hay reproducciones con {' y '.join(elegidos)}. "
                "Prueba con otro valor o elige «Todos» en el filtro.", icon=":material/search_off:")
    else:
        st.info("Todavía no hay reproducciones cargadas en el Data Warehouse. "
                "Ejecuta el ETL y vuelve a abrir la página.", icon=":material/search_off:")
    st.stop()


def ver_datos(datos, archivo):
    """Para los graficos que no tienen tabla: los datos quedan
    dentro de un desplegable, con su boton de descarga."""
    with st.expander("Ver datos y descargar"):
        tabla(datos, archivo)


# Colores del nuevo diseño
COLORES = {
    "azul": ("#7440D5", "#B59AEF"),
    "lila": ("#914FE5", "#C6A7F2"),
    "rosa": ("#D875C4", "#F0B9E1"),
    "verde": ("#38A58B", "#A5E0D1"),
}


def aplicar_estilo():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Outfit:wght@500;600;700;800&display=swap');

    /* Fondo principal */
    .stApp {
        background: #FAFAFD;
        color: #11183D;
        font-family: 'Inter', sans-serif;
    }

    header[data-testid="stHeader"] {
        background: #FAFAFD;
    }

    /* Menú lateral morado */
    section[data-testid="stSidebar"] {
        background: #270B55;
        border-right: none;
    }

    [data-testid="stNavSectionHeader"] p {
        color: #D0B4F8 !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        letter-spacing: 1.5px;
        text-transform: uppercase;
    }

    a[data-testid="stSidebarNavLink"] {
        border-radius: 10px;
        padding-left: 14px;
    }

    a[data-testid="stSidebarNavLink"] p {
        color: #F0E9FF !important;
        font-weight: 500;
    }

    a[data-testid="stSidebarNavLink"]:hover {
        background: #42167C;
    }

    a[data-testid="stSidebarNavLink"][aria-current="page"] {
        background: #853DEB;
    }

    a[data-testid="stSidebarNavLink"][aria-current="page"] p {
        color: white !important;
        font-weight: 700;
    }

    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #D0B4F8;
    }

    /* Tipografía */
    h1, h2, h3 {
        font-family: 'Outfit', sans-serif !important;
        color: #11183D;
        font-weight: 700 !important;
    }

    .etiqueta-top {
        color: #7740CE;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        text-align: left;
        margin-bottom: 8px;
    }

    .titulo {
        font-family: 'Outfit', sans-serif;
        font-size: clamp(32px, 4vw, 48px) !important;
        font-weight: 800 !important;
        color: #11183D;
        text-align: left;
        line-height: 1.2;
        margin: 4px 0 10px;
    }

    .degradado {
        color: #853DEB;
    }

    .subtitulo {
        color: #626B85;
        font-size: 16px !important;
        text-align: left;
        margin-bottom: 28px;
    }

    /* Indicadores KPI */
    [data-testid="stMetric"] {
        padding: 16px 0;
        border-top: 1px solid #E2E4ED;
    }

    [data-testid="stMetricLabel"] p {
        color: #626B85 !important;
        font-size: 14px !important;
        font-weight: 500;
    }

    [data-testid="stMetricValue"] > div {
        font-family: 'Outfit', sans-serif;
        font-size: 36px;
        font-weight: 700;
        color: #32125F;
    }

    /* Tarjetas de gráficos */
    div[class*="st-key-tarjeta"] {
        background: #FFFFFF;
        border: 1px solid #E6E6F0 !important;
        border-radius: 18px !important;
        padding: 24px !important;
        box-shadow: 0 3px 12px rgba(28, 20, 70, 0.04);
    }

    .pill {
        display: inline-block;
        padding: 5px 12px;
        border-radius: 8px;
        font-weight: 600;
        font-size: 12px;
        margin-bottom: 8px;
    }

    .pill-azul {
        background: #EEE6FF;
        color: #6931BC;
    }

    .pill-lila {
        background: #F0E6FF;
        color: #753AC3;
    }

    .pill-rosa {
        background: #FBE8F5;
        color: #A74387;
    }

    .pill-verde {
        background: #E4F6EE;
        color: #217A65;
    }

    .tarjeta-titulo {
        font-family: 'Outfit', sans-serif;
        font-size: 23px;
        font-weight: 700;
        color: #11183D;
        line-height: 1.3;
        margin: 4px 0 16px;
    }

    /* Filtros */
    [data-baseweb="select"] > div {
        border-radius: 10px;
        background-color: #FFFFFF;
        border-color: #DDDDEC;
    }

    /* Tablas */
    [data-testid="stDataFrame"] {
        border-radius: 12px;
        overflow: hidden;
    }

    </style>
    """, unsafe_allow_html=True)


def titulo(etiqueta, texto_normal, texto_color, subtitulo=""):
    st.markdown(f"""
        <div class="etiqueta-top">{etiqueta}</div>
        <div class="titulo">
            {texto_normal} <span class="degradado">{texto_color}</span>
        </div>
        <div class="subtitulo">{subtitulo}</div>
    """, unsafe_allow_html=True)


def tarjeta(etiqueta, texto, color="azul"):
    clave = "tarjeta_" + "".join(
        c for c in texto.lower() if c.isalnum()
    )

    caja = st.container(border=True, key=clave)

    caja.markdown(f"""
        <span class="pill pill-{color}">{etiqueta}</span>
        <div class="tarjeta-titulo">{texto}</div>
    """, unsafe_allow_html=True)

    return caja


def _configurar(grafico, alto):
    return (
        grafico
        .properties(height=alto, background="transparent")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor="#525B76",
            labelFont="Inter",
            labelFontSize=12,
            gridColor="#ECECF4",
            domain=False,
            ticks=False,
            labelPadding=8,
            title=None
        )
        .configure_text(font="Inter")
    )


def acortar(texto, largo=26):
    """Corta un texto largo en el ultimo espacio antes de 'largo' y agrega '…'.
    Se usa en los KPI (el nombre completo queda en el icono de ayuda)."""
    texto = str(texto)
    if len(texto) <= largo:
        return texto
    corte = texto[:largo].rsplit(" ", 1)[0]
    return corte.rstrip(" ,.:;-") + "…"


def metrica_texto(columna, etiqueta, texto):
    """KPI cuyo valor es un nombre (cuenta, pais...). Si es muy largo se corta
    y el nombre completo se ve en el icono (?) junto al titulo."""
    texto = str(texto)
    corto = acortar(texto)
    columna.metric(etiqueta, corto, help=texto if corto != texto else None)


def _envolver(texto, ancho=40, lineas=2):
    """Parte un nombre largo en maximo 2 lineas para el eje del grafico.
    Si no alcanza, la ultima linea termina en '…' (el nombre completo
    aparece al pasar el mouse)."""
    partes = textwrap.wrap(str(texto), ancho) or [""]
    if len(partes) > lineas:
        partes = partes[:lineas]
        partes[-1] = partes[-1].rstrip(" ,.:;-") + "…"
    return "\n".join(partes)


def _etiquetas_unicas(nombres):
    """Si dos filas tienen el mismo nombre (ej. dos videos llamados igual),
    al segundo se le agrega (2), al tercero (3)... para que Altair no los
    junte en una sola barra (eso sumaba sus vistas y desordenaba el ranking)."""
    contador = {}
    etiquetas = []
    for nombre in nombres:
        contador[nombre] = contador.get(nombre, 0) + 1
        if contador[nombre] == 1:
            etiquetas.append(nombre)
        else:
            etiquetas.append(f"{nombre} ({contador[nombre]})")
    return etiquetas


def grafico_barras(datos, x, y, color="azul",
                   horizontal=False, alto=320):

    fuerte, claro = COLORES[color]

    if horizontal:
        # Ranking: el valor mayor va arriba. El orden se calcula aqui y se le
        # pasa a Altair como lista, asi no depende de como lo ordene Altair.
        datos = datos.sort_values(y, ascending=False, kind="stable").copy()
        datos["etiqueta"] = _etiquetas_unicas([_envolver(n) for n in datos[x]])
        orden = datos["etiqueta"].tolist()

        base = alt.Chart(datos).encode(
            y=alt.Y(
                "etiqueta",
                sort=orden,
                # cada "\n" de la etiqueta es un salto de linea en el eje
                axis=alt.Axis(
                    labelLimit=260, grid=False, labelLineHeight=14,
                    labelExpr="split(datum.value, '\\n')",
                    # los nombres de 2 lineas se suben 7px para quedar centrados en su barra
                    labelOffset={"condition": {"test": "indexof(datum.value, '\\n') >= 0",
                                               "value": -7}, "value": 0},
                )
            ),
            x=alt.X(
                y,
                axis=alt.Axis(format="~s", labels=False, grid=False)
            ),
            tooltip=_tooltips(datos)
        )

        barras = base.mark_bar(
            cornerRadiusEnd=6,
            height=22,
            color=fuerte
        )
        numeros = base.mark_text(
            align="left",
            dx=8,
            color="#222044",
            fontWeight=600
        ).encode(
            text=alt.Text(y, format=",")
        )
    else:
        base = alt.Chart(datos).encode(
            x=alt.X(
                x,
                sort=None,
                axis=alt.Axis(
                    labelAngle=0 if len(datos) <= 6 else -35,
                    labelLimit=120
                )
            ),
            y=alt.Y(
                y,
                axis=alt.Axis(format=",.0f", grid=True)
            ),
            tooltip=_tooltips(datos)
        )
        barras = base.mark_bar(
            cornerRadiusTopLeft=6,
            cornerRadiusTopRight=6,
            color=fuerte
        )
        numeros = base.mark_text(
            dy=-10,
            color="#222044",
            fontWeight=600
        ).encode(
            text=alt.Text(y, format=",")
        )
    st.altair_chart(
        _configurar(barras + numeros, alto),
        width="stretch",
        theme=None
    )

def grafico_linea(datos, x, y, color="azul", alto=340):
    fuerte, claro = COLORES[color]
    base = alt.Chart(datos).encode(
        x=alt.X(
            x,
            type="ordinal",
            sort=None,
            axis=alt.Axis(
                labelAngle=-45,
                labelOverlap=True
            )
        ),
        y=alt.Y(
            y,
            axis=alt.Axis(format=",.0f")
        ),
        tooltip=_tooltips(datos)
    )

    area = base.mark_area(
        interpolate="monotone",
        color=fuerte,
        opacity=0.12
    )

    linea = base.mark_line(
        interpolate="monotone",
        color=fuerte,
        strokeWidth=2.5
    )

    st.altair_chart(
        _configurar(area + linea, alto),
        width="stretch",
        theme=None
    )

def grafico_calor(datos, alto=300):
    """Mapa de calor: dias de la semana (filas) x horas del día (columnas).
    Mientras más oscuro el cuadro, más reproducciones.
    El orden de días y horas lo da la consulta SQL (ORDER BY)."""
    fuerte, claro = COLORES["azul"]
    dias = list(dict.fromkeys(datos["dia"]))              # Lunes ... Domingo
    horas = list(dict.fromkeys(datos["etiqueta_hora"]))   # 00:00 ... 23:00

    grafico = alt.Chart(datos).mark_rect(cornerRadius=4, stroke="white", strokeWidth=2).encode(
        x=alt.X("etiqueta_hora", sort=horas, axis=alt.Axis(labelAngle=-45, grid=False)),
        y=alt.Y("dia", sort=dias, axis=alt.Axis(grid=False)),
        color=alt.Color("reproducciones",
                        scale=alt.Scale(range=["#F3EEFC", claro, fuerte]),
                        legend=alt.Legend(title="Reproducciones", format=",.0f", orient="bottom",
                                          gradientLength=260, titleFontWeight=600)),
        tooltip=[alt.Tooltip("dia", title="Día"),
                 alt.Tooltip("etiqueta_hora", title="Hora"),
                 alt.Tooltip("reproducciones", title="Reproducciones", format=",")],
    )
    st.altair_chart(_configurar(grafico, alto), width="stretch", theme=None)