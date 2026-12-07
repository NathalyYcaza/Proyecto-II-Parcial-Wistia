
import altair as alt
import pandas as pd
import streamlit as st

# Nombres que se muestran al usuario para cada columna que devuelven las
# funciones SQL (tooltips de los graficos, tablas y archivos CSV).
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
        datos["etiqueta"] = _etiquetas_unicas(datos[x].astype(str))
        orden = datos["etiqueta"].tolist()

        base = alt.Chart(datos).encode(
            y=alt.Y(
                "etiqueta",
                sort=orden,
                axis=alt.Axis(labelLimit=260, grid=False)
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
