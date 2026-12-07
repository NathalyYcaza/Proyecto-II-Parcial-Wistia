import altair as alt
import streamlit as st

# Colores de cada etiqueta / gráfico: (color fuerte, color claro)
COLORES = {
    "azul":  ("#3D5AFE", "#8C9BFF"),
    "lila":  ("#8E6BFF", "#D6B8FF"),
    "rosa":  ("#E05BC1", "#FFB3E6"),
    "verde": ("#2FBF71", "#B8F0A8"),
}


def aplicar_estilo():
    st.markdown("""
    <style>
    @import url("https://fonts.googleapis.com/css2?family=Outfit:wght@600;700;800;900&family=Inter:wght@400;500;600;700&display=swap");

    /* ---------- Fondo ---------- */
    .stApp {
        background: radial-gradient(circle at 15% 20%, #13259A 0%, transparent 32%),
                    radial-gradient(circle at 90% 55%, #3D1580 0%, transparent 35%),
                    #000A3A;
    }
    header[data-testid="stHeader"] { background: transparent; }

    /* ---------- Menú de la izquierda ---------- */
    section[data-testid="stSidebar"] { background-color: #00062A; border-right: 1px solid #141E5C; }
    [data-testid="stNavSectionHeader"] p {
        color: #8C9BFF !important;
        font-size: 12px !important;
        font-weight: 700 !important;
        letter-spacing: 2px;
        text-transform: uppercase;
    }
    a[data-testid="stSidebarNavLink"] { border-radius: 999px; padding-left: 16px; }
    a[data-testid="stSidebarNavLink"] p { font-weight: 500; color: #D6DCFF; }
    a[data-testid="stSidebarNavLink"][aria-current="page"] { background-color: #3D5AFE; }
    a[data-testid="stSidebarNavLink"][aria-current="page"] p { color: white; font-weight: 700; }

    /* ---------- Títulos ---------- */
    h1, h2, h3 { font-family: 'Outfit', sans-serif !important; font-weight: 800 !important; }
    .etiqueta-top {
        color: #A5B4FF; font-weight: 700; letter-spacing: 2px;
        text-transform: uppercase; text-align: center;
    }
    .titulo {
        font-family: 'Outfit', sans-serif; font-size: 60px !important; font-weight: 900 !important;
        color: white; text-align: center; line-height: 1.1; margin: 10px 0;
    }
    .degradado {
        background: linear-gradient(90deg, #A5B4FF, #C9A7FF, #F48FD8);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .subtitulo { color: #D6DCFF; font-size: 20px !important; text-align: center; margin-bottom: 30px; }

    /* ---------- KPIs (como los números grandes de Wistia: 4x, +116%) ---------- */
    [data-testid="stMetric"] {
        border-top: 1px solid rgba(255, 255, 255, 0.18);
        padding-top: 18px;
    }
    [data-testid="stMetricLabel"] p { color: #D6DCFF !important; font-size: 15px !important; }
    [data-testid="stMetricValue"] > div {
        font-family: 'Outfit', sans-serif; font-weight: 900; font-size: 44px;
        background: linear-gradient(90deg, #8C9BFF, #C9A7FF, #F48FD8);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }

    /* ---------- Tarjetas redondeadas ---------- */
    div[class*="st-key-tarjeta"] {
        background-color: rgba(8, 18, 80, 0.65);
        border: 1px solid #1E2A6E !important;
        border-radius: 32px !important;
        padding: 28px 30px !important;
    }
    .pill {
        display: inline-block; padding: 5px 16px; border-radius: 999px;
        font-weight: 700; font-size: 15px; margin-bottom: 6px;
    }
    .pill-azul  { background: #C7D0FF; color: #0A1A6B; }
    .pill-lila  { background: #E9C9FF; color: #3B0A66; }
    .pill-rosa  { background: #FFC6EA; color: #5A0B45; }
    .pill-verde { background: #B8F0A8; color: #0F3D0A; }
    .tarjeta-titulo {
        font-family: 'Outfit', sans-serif; font-size: 26px; font-weight: 800;
        color: white; line-height: 1.2; margin: 6px 0 10px 0;
    }

    /* ---------- Filtros y tablas ---------- */
    [data-baseweb="select"] > div { border-radius: 14px; background-color: #0B1A5C; }
    [data-testid="stDataFrame"] { border-radius: 18px; overflow: hidden; }
    </style>
    """, unsafe_allow_html=True)


def titulo(etiqueta, texto_normal, texto_color, subtitulo=""):
    """Encabezado grande. El tercer texto sale en degradado."""
    st.markdown(f"""
        <div class="etiqueta-top">{etiqueta}</div>
        <div class="titulo">{texto_normal} <span class="degradado">{texto_color}</span></div>
        <div class="subtitulo">{subtitulo}</div>
    """, unsafe_allow_html=True)


def tarjeta(etiqueta, texto, color="azul"):
    """Caja redondeada con una etiqueta de color arriba y un título.
    Uso:  with tarjeta("Analytics", "Reproducciones por mes", "verde"):
              grafico_linea(...)"""
    clave = "tarjeta_" + "".join(c for c in texto.lower() if c.isalnum())
    caja = st.container(border=True, key=clave)
    caja.markdown(f"""
        <span class="pill pill-{color}">{etiqueta}</span>
        <div class="tarjeta-titulo">{texto}</div>
    """, unsafe_allow_html=True)
    return caja


def _configurar(grafico, alto):
    """Quita el fondo y pone ejes suaves (sin líneas de borde)."""
    return (grafico
            .properties(height=alto, background="transparent")
            .configure_view(strokeWidth=0)
            .configure_axis(labelColor="#C9D1FF", labelFont="Inter", labelFontSize=12,
                            gridColor="rgba(255,255,255,0.08)", domain=False, ticks=False,
                            labelPadding=8, title=None)
            .configure_text(font="Inter"))


def grafico_barras(datos, x, y, color="azul", horizontal=False, alto=320):
    """Barras redondeadas con degradado y el número en cada barra.
    El orden lo da la consulta SQL (ORDER BY), aquí no se reordena."""
    fuerte, claro = COLORES[color]

    if horizontal:
        relleno = alt.Gradient(gradient="linear", x1=0, x2=1, y1=1, y2=1,
                               stops=[alt.GradientStop(color=fuerte, offset=0),
                                      alt.GradientStop(color=claro, offset=1)])
        base = alt.Chart(datos).encode(
            y=alt.Y(x, sort=None, axis=alt.Axis(labelLimit=260, grid=False)),
            x=alt.X(y, axis=alt.Axis(format="~s", labels=False, grid=False)),
            tooltip=list(datos.columns),
        )
        barras = base.mark_bar(cornerRadiusEnd=10, height=22, color=relleno)
        numeros = base.mark_text(align="left", dx=8, color="white", fontWeight=700).encode(
            text=alt.Text(y, format=","))
    else:
        relleno = alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                               stops=[alt.GradientStop(color=fuerte, offset=0),
                                      alt.GradientStop(color=claro, offset=1)])
        base = alt.Chart(datos).encode(
            x=alt.X(x, sort=None, axis=alt.Axis(labelAngle=0 if len(datos) <= 6 else -35, labelLimit=120)),
            y=alt.Y(y, axis=alt.Axis(format="~s", grid=True)),
            tooltip=list(datos.columns),
        )
        barras = base.mark_bar(cornerRadiusTopLeft=12, cornerRadiusTopRight=12, color=relleno)
        numeros = base.mark_text(dy=-10, color="white", fontWeight=700).encode(
            text=alt.Text(y, format=".3~s"))

    st.altair_chart(_configurar(barras + numeros, alto), width="stretch", theme=None)


def grafico_linea(datos, x, y, color="azul", alto=340):
    """Línea suave con el área de abajo en degradado."""
    fuerte, claro = COLORES[color]
    relleno = alt.Gradient(gradient="linear", x1=1, x2=1, y1=1, y2=0,
                           stops=[alt.GradientStop(color="rgba(61,90,254,0)", offset=0),
                                  alt.GradientStop(color=fuerte, offset=1)])
    base = alt.Chart(datos).encode(
        x=alt.X(x, type="ordinal", sort=None, axis=alt.Axis(labelAngle=-45, labelOverlap=True)),
        y=alt.Y(y, axis=alt.Axis(format="~s")),
        tooltip=list(datos.columns),
    )
    area = base.mark_area(interpolate="monotone", color=relleno, opacity=0.6)
    linea = base.mark_line(interpolate="monotone", color=claro, strokeWidth=3)
    st.altair_chart(_configurar(area + linea, alto), width="stretch", theme=None)