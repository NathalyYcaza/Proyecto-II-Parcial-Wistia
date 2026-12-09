-- Funciones del dashboard (Wistia DW)
-- filtros
-- Años que tienen reproducciones
CREATE OR REPLACE FUNCTION fn_anios()
RETURNS TABLE (anio smallint)
LANGUAGE sql STABLE AS $$
SELECT DISTINCT f.anio
FROM fact_reproduccion r
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
ORDER BY f.anio DESC;
$$;

-- Tipos de media que se pueden reproducir (Video, Audio)
CREATE OR REPLACE FUNCTION fn_tipos_media()
RETURNS TABLE (tipo varchar)
LANGUAGE sql STABLE AS $$
SELECT DISTINCT m.tipo
FROM dim_media m
WHERE m.categoria = 'Reproducible'
ORDER BY m.tipo;
$$;

-- Zonas geográficas
CREATE OR REPLACE FUNCTION fn_zonas()
RETURNS TABLE (zona varchar)
LANGUAGE sql STABLE AS $$
SELECT DISTINCT u.zona
FROM dim_ubicacion u
WHERE u.zona <> 'Desconocida'
ORDER BY u.zona;
$$;

-- Segmentos de cuentas
CREATE OR REPLACE FUNCTION fn_segmentos()
RETURNS TABLE (segmento varchar)
LANGUAGE sql STABLE AS $$
SELECT DISTINCT c.segmento
FROM dim_cuenta c
WHERE c.segmento <> 'Desconocido'
ORDER BY c.segmento;
$$;


-- resumen

-- KPIs generales del DW
CREATE OR REPLACE FUNCTION fn_resumen_kpis()
RETURNS TABLE (
    reproducciones bigint,
    horas numeric,
    visitantes bigint,
    conversiones bigint,
    leads bigint
)
LANGUAGE sql STABLE AS $$
WITH metricas AS (
    SELECT
        COUNT(*) AS reproducciones,
        ROUND(SUM(segundos_vistos) / 3600, 0) AS horas,
        SUM(conversiones) AS conversiones,
        SUM(leads_nuevos) AS leads
    FROM fact_reproduccion
),
visitantes_unicos AS (
    SELECT
        COUNT(DISTINCT visitante_key) AS visitantes
    FROM fact_reproduccion
)
SELECT
    m.reproducciones,
    m.horas,
    v.visitantes,
    m.conversiones,
    m.leads
FROM metricas m
CROSS JOIN visitantes_unicos v;
$$;


-- Reproducciones y conversiones por año
CREATE OR REPLACE FUNCTION fn_resumen_por_anio()
RETURNS TABLE (
    anio text,
    reproducciones bigint,
    conversiones bigint
)
LANGUAGE sql STABLE AS $$
WITH por_fecha AS (
    SELECT
        fecha_key,
        COUNT(*) AS reproducciones,
        SUM(conversiones) AS conversiones
    FROM fact_reproduccion
    GROUP BY fecha_key
)
SELECT
    f.anio::text,
    SUM(p.reproducciones)::bigint,
    SUM(p.conversiones)::bigint
FROM por_fecha p
JOIN dim_fecha f
    ON p.fecha_key = f.fecha_key
GROUP BY f.anio
ORDER BY f.anio;
$$;



-- top videos

-- KPIs de la página Top videos
CREATE OR REPLACE FUNCTION public.fn_top_videos_kpis(
    p_anio integer,
    p_tipo character varying
)
RETURNS TABLE(
    reproducciones bigint,
    horas numeric,
    pct_completas numeric,
    conversiones bigint
)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    IF p_anio IS NULL AND p_tipo IS NULL THEN
        RETURN QUERY
        SELECT COUNT(*),
               ROUND(SUM(r.segundos_vistos) / 3600, 0),
               ROUND(AVG(r.es_completa) * 100, 1),
               SUM(r.conversiones)
        FROM fact_reproduccion r;
    ELSE
        RETURN QUERY
        SELECT COUNT(*),
               ROUND(SUM(r.segundos_vistos) / 3600, 0),
               ROUND(AVG(r.es_completa) * 100, 1),
               SUM(r.conversiones)
        FROM fact_reproduccion r
        JOIN dim_media m ON r.media_key = m.media_key
        JOIN dim_fecha f ON r.fecha_key = f.fecha_key
        WHERE (p_anio IS NULL OR f.anio = p_anio)
          AND (p_tipo IS NULL OR m.tipo = p_tipo);
    END IF;
END;
$$;


-- Top 10 videos más vistos

CREATE OR REPLACE FUNCTION public.fn_top_videos(
    p_anio integer,
    p_tipo character varying
)
RETURNS TABLE(
    puesto bigint,
    video character varying,
    tipo character varying,
    reproducciones bigint,
    horas_vistas numeric,
    pct_visto_promedio numeric,
    conversiones bigint
)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    IF p_anio IS NULL THEN

        -- Agrupar primero por video
        RETURN QUERY
        WITH por_media AS (
            SELECT
                r.media_key,
                COUNT(*) AS total,
                ROUND(SUM(r.segundos_vistos) / 3600, 1) AS horas,
                ROUND(AVG(r.porcentaje_visto), 1) AS porcentaje,
                SUM(r.conversiones) AS total_conversiones
            FROM fact_reproduccion r
            GROUP BY r.media_key
        )
        SELECT
            ROW_NUMBER() OVER (ORDER BY p.total DESC),
            m.nombre,
            m.tipo,
            p.total,
            p.horas,
            p.porcentaje,
            p.total_conversiones
        FROM por_media p
        JOIN dim_media m ON p.media_key = m.media_key
        WHERE (p_tipo IS NULL OR m.tipo = p_tipo)
        ORDER BY p.total DESC
        LIMIT 10;
    ELSE
        -- Con filtro de año: mantener consulta original
        RETURN QUERY
        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC),
            m.nombre,
            m.tipo,
            COUNT(*),
            ROUND(SUM(r.segundos_vistos) / 3600, 1),
            ROUND(AVG(r.porcentaje_visto), 1),
            SUM(r.conversiones)
        FROM fact_reproduccion r
        JOIN dim_media m ON r.media_key = m.media_key
        JOIN dim_fecha f ON r.fecha_key = f.fecha_key
        WHERE (p_anio IS NULL OR f.anio = p_anio)
          AND (p_tipo IS NULL OR m.tipo = p_tipo)
        GROUP BY m.media_key, m.nombre, m.tipo
        ORDER BY COUNT(*) DESC
        LIMIT 10;

    END IF;
END;
$$;



-- tendencias

-- KPIs: total, promedio mensual y mejor mes
CREATE OR REPLACE FUNCTION public.fn_tendencia_kpis(
    p_anio integer
)
RETURNS TABLE(
    reproducciones bigint,
    promedio_mes numeric,
    mejor_mes text
)
LANGUAGE sql STABLE AS $$
WITH mensual AS MATERIALIZED (
    SELECT
        f.anio_mes,
        COUNT(*) AS total
    FROM fact_reproduccion r
    JOIN dim_fecha f ON r.fecha_key = f.fecha_key
    WHERE (p_anio IS NULL OR f.anio = p_anio)
    GROUP BY f.anio_mes
)
SELECT
    SUM(m.total)::bigint,
    ROUND(AVG(m.total), 0),
    (
        SELECT m2.anio_mes::text
        FROM mensual m2
        ORDER BY m2.total DESC
        LIMIT 1
    )
FROM mensual m;
$$;


-- Reproducciones por mes
CREATE OR REPLACE FUNCTION fn_tendencia_mes(p_anio int)
RETURNS TABLE (mes text, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT f.anio_mes::text, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
GROUP BY f.anio_mes
ORDER BY f.anio_mes;
$$;

-- Reproducciones por día de la semana (lunes a domingo)
CREATE OR REPLACE FUNCTION fn_tendencia_dia(p_anio int)
RETURNS TABLE (dia varchar, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT f.nombre_dia, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
GROUP BY f.dia_semana, f.nombre_dia
ORDER BY f.dia_semana;
$$;

-- Reproducciones por franja horaria (madrugada, mañana, tarde, noche)
CREATE OR REPLACE FUNCTION fn_tendencia_franja(p_anio int)
RETURNS TABLE (franja varchar, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT h.franja, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_hora h ON r.hora_key = h.hora_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
GROUP BY h.orden_franja, h.franja
ORDER BY h.orden_franja;
$$;


-- paises

-- KPIs: número de países, total y país con más vistas
CREATE OR REPLACE FUNCTION fn_paises_kpis(p_anio int, p_zona varchar)
RETURNS TABLE (paises bigint, reproducciones bigint, pais_top varchar)
LANGUAGE sql STABLE AS $$
SELECT COUNT(*),
       SUM(t.total),
       (SELECT t2.pais FROM (
                                SELECT u2.pais, COUNT(*) AS total
                                FROM fact_reproduccion r2
                                         JOIN dim_ubicacion u2 ON r2.ubicacion_key = u2.ubicacion_key
                                         JOIN dim_fecha f2 ON r2.fecha_key = f2.fecha_key
                                WHERE (p_anio IS NULL OR f2.anio = p_anio)
                                  AND (p_zona IS NULL OR u2.zona = p_zona)
                                GROUP BY u2.pais) t2
        ORDER BY t2.total DESC LIMIT 1)
FROM (SELECT u.pais, COUNT(*) AS total
    FROM fact_reproduccion r
    JOIN dim_ubicacion u ON r.ubicacion_key = u.ubicacion_key
    JOIN dim_fecha f ON r.fecha_key = f.fecha_key
    WHERE (p_anio IS NULL OR f.anio = p_anio)
    AND (p_zona IS NULL OR u.zona = p_zona)
    GROUP BY u.pais) t;
$$;

-- Reproducciones por país
CREATE OR REPLACE FUNCTION fn_paises(p_anio int, p_zona varchar)
RETURNS TABLE (puesto bigint, pais varchar, zona varchar, reproducciones bigint,
               visitantes bigint, conversiones bigint)
LANGUAGE sql STABLE AS $$
SELECT ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC),
    u.pais,
       u.zona,
       COUNT(*),
       COUNT(DISTINCT r.visitante_key),
       SUM(r.conversiones)
FROM fact_reproduccion r
         JOIN dim_ubicacion u ON r.ubicacion_key = u.ubicacion_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
  AND (p_zona IS NULL OR u.zona = p_zona)
GROUP BY u.pais, u.zona
ORDER BY COUNT(*) DESC;
$$;


--dispositivos

-- Por tipo (Escritorio / Móvil) con su porcentaje del total
CREATE OR REPLACE FUNCTION fn_dispositivo_tipo(p_anio int)
RETURNS TABLE (tipo varchar, reproducciones bigint, porcentaje numeric)
LANGUAGE sql STABLE AS $$
SELECT d.tipo_dispositivo,
       COUNT(*),
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1)  -- % sobre el total
FROM fact_reproduccion r
         JOIN dim_dispositivo d ON r.dispositivo_key = d.dispositivo_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE d.tipo_dispositivo <> 'Desconocido'
  AND (p_anio IS NULL OR f.anio = p_anio)
GROUP BY d.tipo_dispositivo
ORDER BY COUNT(*) DESC;
$$;

-- Por sistema / plataforma
CREATE OR REPLACE FUNCTION fn_dispositivo_plataforma(p_anio int)
RETURNS TABLE (plataforma varchar, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT d.plataforma, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_dispositivo d ON r.dispositivo_key = d.dispositivo_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE d.tipo_dispositivo <> 'Desconocido'
  AND (p_anio IS NULL OR f.anio = p_anio)
GROUP BY d.plataforma
ORDER BY COUNT(*) DESC;
$$;

-- Por navegador
CREATE OR REPLACE FUNCTION fn_dispositivo_navegador(p_anio int)
RETURNS TABLE (navegador varchar, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT d.navegador, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_dispositivo d ON r.dispositivo_key = d.dispositivo_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE d.tipo_dispositivo <> 'Desconocido'
  AND (p_anio IS NULL OR f.anio = p_anio)
GROUP BY d.navegador
ORDER BY COUNT(*) DESC;
$$;


-- cuentas

-- Reproducciones por segmento
CREATE OR REPLACE FUNCTION fn_cuentas_segmento(p_anio int, p_segmento varchar)
RETURNS TABLE (segmento varchar, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT c.segmento, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_cuenta c ON r.cuenta_key = c.cuenta_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
  AND (p_segmento IS NULL OR c.segmento = p_segmento)
GROUP BY c.segmento
ORDER BY COUNT(*) DESC;
$$;

-- Top 10 cuentas. Se agrupa por cuenta_id porque una misma cuenta
-- puede tener varias versiones en dim_cuenta (historial de cambios).
CREATE OR REPLACE FUNCTION fn_top_cuentas(p_anio int, p_segmento varchar)
RETURNS TABLE (puesto bigint, cuenta varchar, segmento varchar, reproducciones bigint,
               horas_vistas numeric, conversiones bigint)
LANGUAGE sql STABLE AS $$
SELECT ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC),
    MAX(c.nombre),
       MAX(c.segmento),
       COUNT(*),
       ROUND(SUM(r.segundos_vistos) / 3600, 1),
       SUM(r.conversiones)
FROM fact_reproduccion r
         JOIN dim_cuenta c ON r.cuenta_key = c.cuenta_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
  AND (p_segmento IS NULL OR c.segmento = p_segmento)
GROUP BY c.cuenta_id
ORDER BY COUNT(*) DESC
    LIMIT 10;
$$;


-- engagement

-- KPIs de engagement: % visto promedio, % de reproducciones completas,
-- y el día y la hora con más reproducciones
CREATE OR REPLACE FUNCTION fn_engagement_kpis(p_anio int, p_tipo varchar)
RETURNS TABLE (pct_visto_promedio numeric, pct_completas numeric,
               mejor_dia varchar, mejor_hora varchar)
LANGUAGE sql STABLE AS $$
WITH filtrado AS MATERIALIZED (
    SELECT r.porcentaje_visto, r.es_completa, f.nombre_dia, h.etiqueta
    FROM fact_reproduccion r
    JOIN dim_fecha f ON r.fecha_key = f.fecha_key
    JOIN dim_hora h ON r.hora_key = h.hora_key
    JOIN dim_media m ON r.media_key = m.media_key
    WHERE (p_anio IS NULL OR f.anio = p_anio)
      AND (p_tipo IS NULL OR m.tipo = p_tipo)
)
SELECT ROUND(AVG(porcentaje_visto), 1),
       ROUND(AVG(es_completa) * 100, 1),
       (SELECT nombre_dia FROM filtrado
        GROUP BY nombre_dia ORDER BY COUNT(*) DESC LIMIT 1),
       (SELECT etiqueta FROM filtrado
        GROUP BY etiqueta ORDER BY COUNT(*) DESC LIMIT 1)
FROM filtrado;
$$;

-- Mapa de calor: reproducciones por día de la semana y hora del día
CREATE OR REPLACE FUNCTION fn_engagement_calor(p_anio int, p_tipo varchar)
RETURNS TABLE (dia_semana smallint, dia varchar, hora smallint,
               etiqueta_hora varchar, reproducciones bigint)
LANGUAGE sql STABLE AS $$
SELECT f.dia_semana, f.nombre_dia, h.hora, h.etiqueta, COUNT(*)
FROM fact_reproduccion r
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
         JOIN dim_hora h ON r.hora_key = h.hora_key
         JOIN dim_media m ON r.media_key = m.media_key
WHERE (p_anio IS NULL OR f.anio = p_anio)
  AND (p_tipo IS NULL OR m.tipo = p_tipo)
GROUP BY f.dia_semana, f.nombre_dia, h.hora, h.etiqueta
ORDER BY f.dia_semana, h.hora;
$$;

-- % visto y % de reproducciones completas según la duración del video
CREATE OR REPLACE FUNCTION fn_engagement_duracion(p_anio int, p_tipo varchar)
RETURNS TABLE (duracion varchar, reproducciones bigint,
               pct_visto_promedio numeric, pct_completas numeric)
LANGUAGE sql STABLE AS $$
SELECT m.rango_duracion,
       COUNT(*),
       ROUND(AVG(r.porcentaje_visto), 1),
       ROUND(AVG(r.es_completa) * 100, 1)
FROM fact_reproduccion r
         JOIN dim_media m ON r.media_key = m.media_key
         JOIN dim_fecha f ON r.fecha_key = f.fecha_key
WHERE m.rango_duracion <> 'Sin duracion'
  AND (p_anio IS NULL OR f.anio = p_anio)
  AND (p_tipo IS NULL OR m.tipo = p_tipo)
GROUP BY m.rango_duracion
-- de la más corta a la más larga
ORDER BY CASE m.rango_duracion
             WHEN '<1 min' THEN 1
             WHEN '1-5 min' THEN 2
             WHEN '5-15 min' THEN 3
             WHEN '>15 min' THEN 4
             END;
$$;



-- pruebas
-- SELECT * FROM fn_top_videos(2025, 'Video');
-- SELECT * FROM fn_top_videos(NULL, NULL);      -- todos los años y tipos
-- SELECT * FROM fn_tendencia_kpis(2026);
-- SELECT * FROM fn_paises(NULL, 'Latinoamérica');
-- SELECT * FROM fn_dispositivo_tipo(2024);
-- SELECT * FROM fn_top_cuentas(2025, 'Enterprise');
-- pruebas engagement
-- SELECT * FROM fn_engagement_kpis(NULL, NULL);
-- SELECT * FROM fn_engagement_calor(2025, 'Video');
-- SELECT * FROM fn_engagement_duracion(NULL, NULL);