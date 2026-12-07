# Proyecto-II-Parcial-Wistia

Dashboard de Wistia desarrollado con Python, Streamlit y PostgreSQL. - Bases de Datos II · UEES.

La aplicación consume el Data Warehouse `wistia_dw` (modelo estrella) y muestra
indicadores de reproducciones, contenido, audiencia y clientes, con filtros por año,
tipo de media, zona y segmento.

## Integrantes

- Gina Nathaly Ycaza Lainez
- Javier Alejandro Cifuentes Conde
- Roberto Alejandro Falquez Guerrero
- Juan Sebastian Araujo Pacheco

## Estructura del repositorio

```
Proyecto-II-Parcial-Wistia/
├── .streamlit/
│   ├── config.toml              # Colores y tipografía del dashboard (estilo Wistia)
│   ├── secrets.example.toml     # Plantilla de la conexión a PostgreSQL
│   └── secrets.toml             # Conexión real de cada uno (NO se sube)
├── pages/
│   ├── 0_Resumen.py             # KPIs generales y reproducciones/conversiones por año
│   ├── 1_Top_videos.py          # Top 10 videos más vistos (filtro año y tipo)
│   ├── 2_Tendencias.py          # Reproducciones por mes, día de la semana y franja horaria
│   ├── 3_Paises.py              # Audiencia por país (filtro año y zona)
│   ├── 4_Dispositivos.py        # Escritorio vs móvil, plataformas y navegadores
│   └── 5_Cuentas.py             # Cuentas más activas (filtro año y segmento)
├── sql/
│   └── funciones_dashboard.sql  # Funciones de PostgreSQL con todas las consultas
├── conexion.py                  # Conexión a PostgreSQL con psycopg
├── db.py                        # Ejecuta las funciones SQL y devuelve los resultados
├── estilo.py                    # Estilo visual: títulos, tarjetas, KPIs y gráficos
├── inicio.py                    # Archivo principal: menú de la aplicación
├── requirements.txt             # Librerías de Python
└── README.md
```

