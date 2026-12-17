# Proyecto-II-Parcial-Wistia
**Materia:** Base de Datos II | **Periodo:** 2026-2 | **Estado:** Completado
Dashboard analítico de Wistia desarrollado con **Python, Streamlit y PostgreSQL** para el proyecto de **Bases de Datos II · UEES**.

La aplicación consume el Data Warehouse `wistia_dw`, basado en un modelo dimensional de tipo estrella, y permite analizar reproducciones, contenido multimedia, audiencia, dispositivos, engagement y cuentas de clientes.

Incluye indicadores (KPIs), gráficos interactivos, rankings y filtros por año, tipo de media, zona geográfica y segmento de cliente.

## Integrantes

- Gina Nathaly Ycaza Lainez
- Javier Alejandro Cifuentes Conde
- Roberto Alejandro Falquez Guerrero
- Juan Sebastian Araujo Pacheco

## Tecnologías utilizadas

- **Python:** desarrollo de la aplicación.
- **Streamlit:** interfaz web del dashboard.
- **PostgreSQL 18:** almacenamiento y consultas del Data Warehouse.
- **psycopg:** conexión entre Python y PostgreSQL.
- **Pandas:** procesamiento de resultados.
- **Altair:** visualización de datos.

## Estructura del repositorio

```text
Proyecto-II-Parcial-Wistia/
├── .streamlit/
│   ├── config.toml              # Colores y tipografía del dashboard
│   └── secrets.example.toml     # Plantilla de conexión a PostgreSQL
├── pages/
│   ├── 0_Resumen.py             # KPIs generales y análisis por año
│   ├── 1_Top_videos.py          # Top 10 de contenidos más vistos
│   ├── 2_Tendencias.py          # Reproducciones por mes, día y hora
│   ├── 3_Paises.py              # Análisis de audiencia por ubicación
│   ├── 4_Dispositivos.py        # Dispositivos, plataformas y navegadores
│   ├── 5_Cuentas.py             # Cuentas y segmentos más activos
│   └── 6_Engagement.py          # Interacción, mapa de calor y duración
├── pruebas/
│   └── prueba_filtros.py        # Pruebas funcionales y de consistencia
├── sql/
│   └── funciones_dashboard.sql  # Funciones SQL del Data Warehouse
├── conexion.py                  # Conexión con PostgreSQL
├── db.py                        # Ejecución de consultas SQL
├── estilo.py                    # Diseño visual del dashboard
├── inicio.py                    # Página principal y navegación
├── requirements.txt             # Dependencias de Python
└── README.md
```

El archivo `.streamlit/secrets.toml` se crea localmente para configurar las credenciales de PostgreSQL y **no debe incluirse en GitHub**.

## Módulos del dashboard

### 1. Resumen

Presenta los indicadores generales del Data Warehouse:

- Reproducciones totales.
- Horas vistas.
- Visitantes únicos.
- Conversiones.
- Leads nuevos.
- Gráficos de reproducciones y conversiones por año.

### 2. Top videos

Muestra los diez contenidos multimedia con más reproducciones.

Permite filtrar por año y tipo de contenido (Video o Audio) y consultar reproducciones, horas vistas, porcentaje de reproducciones completas y conversiones.

### 3. Tendencias

Analiza cómo cambian las reproducciones a lo largo del tiempo mediante gráficos por mes, día de la semana y franja horaria.

Incluye indicadores de reproducciones, promedio mensual y mejor mes.

### 4. Países

Analiza la distribución geográfica de las reproducciones.

Permite filtrar por año y zona geográfica, consultar los países con más reproducciones y visualizar indicadores generales de audiencia.

### 5. Dispositivos

Muestra las reproducciones según el tipo de dispositivo, plataforma y navegador.

Permite comparar el uso de escritorio y móvil e identificar los navegadores y plataformas más utilizados.

### 6. Cuentas

Permite analizar las cuentas de clientes según el año y su segmento.

Incluye indicadores de cuentas más activas, reproducciones por segmento y un ranking de las diez cuentas con mayor actividad.

### 7. Engagement

Analiza la interacción de los usuarios con los contenidos multimedia.

Incluye:

- Porcentaje promedio del contenido visto.
- Porcentaje de reproducciones completas.
- Día de la semana con mayor actividad.
- Hora con mayor actividad.
- Mapa de calor de reproducciones por día y hora.
- Análisis de reproducciones y porcentajes de visualización según la duración del contenido.

Permite filtrar por año y tipo de contenido.

## Data Warehouse y consultas SQL

La aplicación utiliza el Data Warehouse `wistia_dw`, implementado en PostgreSQL.

Las consultas del dashboard se realizan mediante funciones SQL almacenadas en la base de datos.

El archivo `sql/funciones_dashboard.sql` contiene **22 funciones**, correspondientes a indicadores generales, contenidos, tendencias, países, dispositivos, cuentas y engagement.

Durante el desarrollo se revisaron y optimizaron consultas SQL utilizando `EXPLAIN (ANALYZE, BUFFERS)` de PostgreSQL, comparando tiempos de ejecución y uso de recursos.

Las optimizaciones incluyen estrategias de agrupación previa, reducción de operaciones innecesarias y tratamiento específico de consultas con y sin filtros.

## Requisitos previos

Para ejecutar el dashboard localmente se necesita:

- Python y las dependencias indicadas en `requirements.txt`.
- PostgreSQL disponible y en funcionamiento.
- El Data Warehouse `wistia_dw` creado y poblado.
- Las tablas dimensionales y de hechos correspondientes.
- Las funciones SQL del dashboard instaladas.
- Credenciales válidas para conectarse a PostgreSQL.

## Instalación y ejecución

### 1. Obtener el repositorio

Clonar el proyecto desde GitHub:

```bash
git clone https://github.com/NathalyYcaza/Proyecto-II-Parcial-Wistia.git
```

Entrar a la carpeta:

```bash
cd Proyecto-II-Parcial-Wistia
```

### 2. Crear el entorno virtual

```bash
python -m venv .venv
```

Activarlo en PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la conexión a PostgreSQL

Crear el archivo:

```text
.streamlit/secrets.toml
```

Utilizar como referencia:

```text
.streamlit/secrets.example.toml
```

Completar los valores de conexión correspondientes al servidor PostgreSQL local.

No publicar contraseñas ni datos privados de conexión.

### 5. Preparar la base de datos

Comprobar que el Data Warehouse `wistia_dw` esté creado, que las tablas contengan datos y que las 22 funciones estén instaladas.

Si las funciones todavía no existen, ejecutar el archivo:

```text
sql/funciones_dashboard.sql
```

desde pgAdmin, conectado a `wistia_dw`.

Este script requiere que las tablas de hechos y dimensiones ya existan.

### 6. Iniciar el dashboard

Desde la carpeta principal del proyecto:

```bash
streamlit run inicio.py
```

Streamlit mostrará la dirección local de acceso a la aplicación en el navegador.

## Pruebas funcionales

El proyecto incluye pruebas automáticas para comprobar el funcionamiento de las siete páginas y la consistencia de los datos.

Con PostgreSQL encendido y `.streamlit/secrets.toml` configurado, ejecutar:

```bash
python pruebas/prueba_filtros.py
```

Las pruebas comprueban:

- La carga de las siete páginas.
- Las combinaciones de filtros disponibles.
- La ausencia de excepciones durante las pruebas.
- La presencia de gráficos o mensajes cuando no existen datos.
- La consistencia entre totales y agrupaciones.
- El orden de los rankings.
- La aplicación correcta de filtros por tipo, zona y segmento.
- La coherencia de los indicadores de Engagement.

**Resultado de la última ejecución realizada:**

```text
302 de 302 pruebas correctas
```

Este resultado corresponde al entorno y los datos utilizados durante la verificación del proyecto.

## Consideraciones

- La aplicación necesita acceso a PostgreSQL para consultar datos.
- Las funciones SQL deben estar instaladas antes de ejecutar los módulos.
- Los resultados dependen de la información cargada en el Data Warehouse.
- Las credenciales de conexión deben mantenerse fuera del repositorio.
- Las modificaciones del modelo de datos o de las funciones SQL pueden requerir actualizar las consultas de la aplicación.

## Proyecto académico

Proyecto desarrollado para **Bases de Datos II**, Universidad de Especialidades Espíritu Santo (UEES).
