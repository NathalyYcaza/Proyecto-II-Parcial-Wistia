from decimal import Decimal

import pandas as pd
import psycopg
import streamlit as st

from conexion import conectar


def _detener(mensaje, error=None):
    st.error(mensaje, icon=":material/error:")
    if error is not None:
        with st.expander("Detalle técnico"):
            st.code(str(error))
    st.stop()


def consultar(sql, parametros=None):
    """Ejecuta un SELECT y devuelve el resultado como tabla (DataFrame).
    Si algo falla muestra un mensaje claro en la pagina en vez del error tecnico."""
    try:
        with conectar() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(sql, parametros)
                filas = cursor.fetchall()
                columnas = [col.name for col in cursor.description]
    except FileNotFoundError:
        _detener("No existe el archivo .streamlit/secrets.toml. Copia secrets.example.toml "
                 "con ese nombre y coloca tus datos de PostgreSQL.")
    except psycopg.OperationalError as error:
        _detener("No se pudo conectar a PostgreSQL. Revisa que el servidor esté encendido "
                 "y los datos de .streamlit/secrets.toml.", error)
    except psycopg.errors.UndefinedFunction as error:
        _detener("Faltan funciones en la base de datos. Ejecuta sql/funciones_dashboard.sql "
                 "sobre wistia_dw.", error)
    datos = pd.DataFrame(filas, columns=columnas)

    # PostgreSQL devuelve los NUMERIC como Decimal y pandas los guarda como
    # texto ("object"). Altair los mostraba mal en los tooltips (ej. "\"367\""
    # en vez de 36.7). Se pasan a float para que se traten como numeros.
    for columna in datos.columns:
        if datos[columna].map(lambda v: isinstance(v, Decimal)).any():
            datos[columna] = datos[columna].astype(float)
    return datos


def opciones(sql, primera="Todos"):
    """Lista para un filtro: 'Todos' + lo que devuelva la función de la BD."""
    datos = consultar(sql)
    return [primera] + datos.iloc[:, 0].tolist()


def valor(opcion):
    """'Todos' o 'Todas' se manda a la base como NULL (sin filtro)."""
    if opcion in ("Todos", "Todas"):
        return None
    return opcion