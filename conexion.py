
from pathlib import Path
import tomllib
import psycopg

def conectar():
    ruta = Path(__file__).parent / ".streamlit" / "secrets.toml"

    with open(ruta, "rb") as archivo:
        datos = tomllib.load(archivo)["postgres"]

    return psycopg.connect(**datos)


if __name__ == "__main__":
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT current_database()")
            nombre = cursor.fetchone()[0]
            print("Conexión correcta a", nombre)
