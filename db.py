import pandas as pd
from conexion import conectar


def consultar(sql, parametros=None):
    """Ejecuta un SELECT y devuelve el resultado como tabla (DataFrame)."""
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(sql, parametros)
            filas = cursor.fetchall()
            columnas = [col.name for col in cursor.description]
    return pd.DataFrame(filas, columns=columnas)


def opciones(sql, primera="Todos"):
    """Lista para un filtro: 'Todos' + lo que devuelva la función de la BD."""
    datos = consultar(sql)
    return [primera] + datos.iloc[:, 0].tolist()


def valor(opcion):
    """'Todos' o 'Todas' se manda a la base como NULL (sin filtro)."""
    if opcion in ("Todos", "Todas"):
        return None
    return opcion