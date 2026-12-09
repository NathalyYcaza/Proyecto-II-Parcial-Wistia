# =====================================================================
#  Pruebas funcionales del dashboard (filtros, datos y mensajes)
#
#  Uso (desde la carpeta del proyecto, con PostgreSQL encendido):
#      python pruebas/prueba_filtros.py
#
#  1. Abre cada pagina y prueba TODAS las combinaciones de sus filtros:
#     la pagina no debe dar error y debe mostrar graficos o el mensaje
#     de "No hay reproducciones con ...".
#  2. Revisa que los numeros cuadren entre si (ej. la suma por pais es
#     igual al total, el ranking esta ordenado de mayor a menor, el filtro
#     de zona solo deja paises de esa zona, etc.).
# =====================================================================
import itertools
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from streamlit.testing.v1 import AppTest   # noqa: E402
from db import consultar, opciones, valor  # noqa: E402

resultados = []   # (prueba, ok, detalle)


def revisar(prueba, condicion, detalle=""):
    resultados.append((prueba, bool(condicion), detalle))


# ---------------------------------------------------------------------
# 1. Cada pagina con todas las combinaciones de filtros
# ---------------------------------------------------------------------

PAGINAS = [
    "0_Resumen",
    "1_Top_videos",
    "2_Tendencias",
    "3_Paises",
    "4_Dispositivos",
    "5_Cuentas",
    "6_Engagement"
]


for pagina in PAGINAS:
    app = AppTest.from_file(str(RAIZ / "pages" / f"{pagina}.py"), default_timeout=60)
    app.run()
    filtros = [(caja.label, list(range(len(caja.options)))) for caja in app.selectbox]
    combinaciones = list(itertools.product(*[indices for _, indices in filtros]))

    for combinacion in combinaciones:
        for (etiqueta, _), indice in zip(filtros, combinacion):
            next(c for c in app.selectbox if c.label == etiqueta).select_index(indice)
        app.run()
        elegido = ", ".join(f"{c.label}={c.value}" for c in app.selectbox) or "sin filtros"
        graficos = len(app.get("vega_lite_chart"))
        mensajes = [m.value for m in app.info if "No hay reproducciones" in m.value]
        revisar(f"{pagina} [{elegido}]",
                not app.exception and (graficos > 0 or mensajes),
                app.exception[0].message if app.exception else
                f"{graficos} graficos" if graficos else "mensaje: sin datos")

# ---------------------------------------------------------------------
# 2. Que los datos cuadren
# ---------------------------------------------------------------------
anios = opciones("SELECT * FROM fn_anios()")
tipos = opciones("SELECT * FROM fn_tipos_media()")
zonas = opciones("SELECT * FROM fn_zonas()", "Todas")
segmentos = opciones("SELECT * FROM fn_segmentos()")


def ordenado(datos, columna="reproducciones"):
    return datos[columna].is_monotonic_decreasing


total = consultar("SELECT * FROM fn_resumen_kpis()")["reproducciones"][0]
por_anio = consultar("SELECT * FROM fn_resumen_por_anio()")
revisar("Resumen: suma por año = total", por_anio["reproducciones"].sum() == total,
        f"{por_anio['reproducciones'].sum()} vs {total}")

for anio in anios:
    p = [valor(anio)]
    kpi = consultar("SELECT * FROM fn_tendencia_kpis(%s)", p)["reproducciones"][0] or 0
    for funcion in ("fn_tendencia_mes", "fn_tendencia_dia", "fn_tendencia_franja"):
        suma = consultar(f"SELECT * FROM {funcion}(%s)", p)["reproducciones"].sum()
        revisar(f"Tendencias {anio}: suma de {funcion} = total", suma == kpi, f"{suma} vs {kpi}")

    tipos_disp = consultar("SELECT * FROM fn_dispositivo_tipo(%s)", p)
    if not tipos_disp.empty:
        revisar(f"Dispositivos {anio}: porcentajes suman 100",
                abs(tipos_disp["porcentaje"].sum() - 100) <= 0.2, tipos_disp["porcentaje"].sum())

    for tipo in tipos:
        top = consultar("SELECT * FROM fn_top_videos(%s, %s)", [valor(anio), valor(tipo)])
        kpi = consultar("SELECT * FROM fn_top_videos_kpis(%s, %s)", [valor(anio), valor(tipo)])
        revisar(f"Top videos {anio}/{tipo}: maximo 10 y de mayor a menor",
                len(top) <= 10 and ordenado(top), f"{len(top)} filas")
        revisar(f"Top videos {anio}/{tipo}: el top no supera al total",
                top["reproducciones"].sum() <= (kpi["reproducciones"][0] or 0))
        if valor(tipo):
            revisar(f"Top videos {anio}/{tipo}: solo del tipo elegido", (top["tipo"] == tipo).all())

    for zona in zonas:
        paises = consultar("SELECT * FROM fn_paises(%s, %s)", [valor(anio), valor(zona)])
        kpi = consultar("SELECT * FROM fn_paises_kpis(%s, %s)", [valor(anio), valor(zona)])
        revisar(f"Países {anio}/{zona}: suma por país = total",
                paises["reproducciones"].sum() == (kpi["reproducciones"][0] or 0))
        revisar(f"Países {anio}/{zona}: de mayor a menor", ordenado(paises))
        if valor(zona):
            revisar(f"Países {anio}/{zona}: solo países de la zona", (paises["zona"] == zona).all())

    for segmento in segmentos:
        top = consultar("SELECT * FROM fn_top_cuentas(%s, %s)", [valor(anio), valor(segmento)])
        revisar(f"Cuentas {anio}/{segmento}: maximo 10 y de mayor a menor",
                len(top) <= 10 and ordenado(top), f"{len(top)} filas")
        if valor(segmento):
            revisar(f"Cuentas {anio}/{segmento}: solo del segmento elegido",
                    (top["segmento"] == segmento).all())

# ---------------------------------------------------------------------
# 3. Validaciones de Engagement
# ---------------------------------------------------------------------
for anio, tipo in [(None, None), (2026, "Video")]:
    parametros = [anio, tipo]
    escenario = f"{anio or 'Todos'}/{tipo or 'Todos'}"

    kpis = consultar(
        "SELECT * FROM fn_engagement_kpis(%s, %s)",
        parametros
    )

    calor = consultar(
        "SELECT * FROM fn_engagement_calor(%s, %s)",
        parametros
    )

    duracion = consultar(
        "SELECT * FROM fn_engagement_duracion(%s, %s)",
        parametros
    )

    total = consultar(
        "SELECT * FROM fn_top_videos_kpis(%s, %s)",
        parametros
    )["reproducciones"].iloc[0]

    revisar(
        f"Engagement {escenario}: mapa de calor = total",
        calor["reproducciones"].sum() == total
    )

    revisar(
        f"Engagement {escenario}: porcentajes validos",
        (
            kpis["pct_visto_promedio"].between(0, 100).all()
            and kpis["pct_completas"].between(0, 100).all()
        )
    )

    revisar(
        f"Engagement {escenario}: duracion no supera total",
        duracion["reproducciones"].sum() <= total
    )

# ---------------------------------------------------------------------
# Resultado
# ---------------------------------------------------------------------
fallas = [r for r in resultados if not r[1]]
for prueba, ok, detalle in resultados:
    if not ok:
        print(f"FALLA  {prueba}  ->  {detalle}")
print(f"\n{len(resultados) - len(fallas)} de {len(resultados)} pruebas correctas")
sys.exit(1 if fallas else 0)
