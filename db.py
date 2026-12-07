from decimal import Decimal

import pandas as pd
from conexion import conectar


def consultar(sql, parametros=None):
    """Ejecuta un SELECT y devuelve el resultado como tabla (DataFrame)."""
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, parametros)
            filas = cursor.fetchall()
            columnas = [col.name for col in cursor.description]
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