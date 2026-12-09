-- Wistia Data Warehouse - Funciones SQL vigentes
-- Exportadas desde PostgreSQL 18 y preparadas como script ejecutable.
-- Contiene 19 definiciones; la configuracion work_mem de fn_top_videos se preserva.
-- Requiere que las tablas fact_ y dim_ ya existan en public.

CREATE OR REPLACE FUNCTION public.fn_anios()
 RETURNS TABLE(anio smallint)
 LANGUAGE sql
 STABLE
AS $function$
    SELECT DISTINCT
        f.anio
    FROM dim_fecha f
    WHERE EXISTS (
        SELECT 1
        FROM fact_reproduccion r
        WHERE r.fecha_key = f.fecha_key
    )
    ORDER BY f.anio DESC;
$function$;


CREATE OR REPLACE FUNCTION public.fn_cuentas_segmento(p_anio integer, p_segmento character varying)
 RETURNS TABLE(segmento character varying, reproducciones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN

    IF p_anio IS NULL AND p_segmento IS NULL THEN

        -- Sin filtros: agrupar primero por cuenta
        RETURN QUERY
        WITH por_cuenta AS MATERIALIZED (
            SELECT
                cuenta_key,
                COUNT(*) AS total
            FROM fact_reproduccion
            GROUP BY cuenta_key
        )
        SELECT
            c.segmento,
            SUM(p.total)::bigint
        FROM por_cuenta p
        JOIN dim_cuenta c
            ON p.cuenta_key = c.cuenta_key
        GROUP BY c.segmento
        ORDER BY SUM(p.total) DESC;

    ELSE

        -- Con filtros: conservar la consulta directa
        RETURN QUERY
        SELECT
            c.segmento,
            COUNT(*)::bigint
        FROM fact_reproduccion r
        JOIN dim_cuenta c
            ON r.cuenta_key = c.cuenta_key
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE (p_anio IS NULL OR f.anio = p_anio)
          AND (p_segmento IS NULL OR c.segmento = p_segmento)
        GROUP BY c.segmento
        ORDER BY COUNT(*) DESC;

    END IF;

END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_dispositivo_navegador(p_anio integer)
 RETURNS TABLE(navegador character varying, reproducciones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NULL THEN

        RETURN QUERY
        WITH por_dispositivo AS MATERIALIZED (
            SELECT
                dispositivo_key,
                COUNT(*) AS total
            FROM fact_reproduccion
            GROUP BY dispositivo_key
        )
        SELECT
            d.navegador,
            SUM(p.total)::bigint
        FROM por_dispositivo p
        JOIN dim_dispositivo d
            ON p.dispositivo_key = d.dispositivo_key
        WHERE d.tipo_dispositivo <> 'Desconocido'
        GROUP BY d.navegador
        ORDER BY SUM(p.total) DESC;

    ELSE

        RETURN QUERY
        SELECT
            d.navegador,
            COUNT(*)::bigint
        FROM fact_reproduccion r
        JOIN dim_dispositivo d
            ON r.dispositivo_key = d.dispositivo_key
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE d.tipo_dispositivo <> 'Desconocido'
          AND f.anio = p_anio
        GROUP BY d.navegador
        ORDER BY COUNT(*) DESC;

    END IF;
END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_dispositivo_plataforma(p_anio integer)
 RETURNS TABLE(plataforma character varying, reproducciones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NULL THEN

        RETURN QUERY
        WITH por_dispositivo AS MATERIALIZED (
            SELECT
                dispositivo_key,
                COUNT(*) AS total
            FROM fact_reproduccion
            GROUP BY dispositivo_key
        )
        SELECT
            d.plataforma,
            SUM(p.total)::bigint
        FROM por_dispositivo p
        JOIN dim_dispositivo d
            ON p.dispositivo_key = d.dispositivo_key
        WHERE d.tipo_dispositivo <> 'Desconocido'
        GROUP BY d.plataforma
        ORDER BY SUM(p.total) DESC;

    ELSE

        RETURN QUERY
        SELECT
            d.plataforma,
            COUNT(*)::bigint
        FROM fact_reproduccion r
        JOIN dim_dispositivo d
            ON r.dispositivo_key = d.dispositivo_key
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE d.tipo_dispositivo <> 'Desconocido'
          AND f.anio = p_anio
        GROUP BY d.plataforma
        ORDER BY COUNT(*) DESC;

    END IF;
END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_dispositivo_tipo(p_anio integer)
 RETURNS TABLE(tipo character varying, reproducciones bigint, porcentaje numeric)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NULL THEN

        RETURN QUERY
        WITH por_dispositivo AS MATERIALIZED (
            SELECT
                dispositivo_key,
                COUNT(*) AS total
            FROM fact_reproduccion
            GROUP BY dispositivo_key
        )
        SELECT
            d.tipo_dispositivo,
            SUM(p.total)::bigint,
            ROUND(
                SUM(p.total) * 100.0 /
                SUM(SUM(p.total)) OVER (), 1
            )
        FROM por_dispositivo p
        JOIN dim_dispositivo d
            ON p.dispositivo_key = d.dispositivo_key
        WHERE d.tipo_dispositivo <> 'Desconocido'
        GROUP BY d.tipo_dispositivo
        ORDER BY SUM(p.total) DESC;

    ELSE

        RETURN QUERY
        SELECT
            d.tipo_dispositivo,
            COUNT(*)::bigint,
            ROUND(
                COUNT(*) * 100.0 /
                SUM(COUNT(*)) OVER (), 1
            )
        FROM fact_reproduccion r
        JOIN dim_dispositivo d
            ON r.dispositivo_key = d.dispositivo_key
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE d.tipo_dispositivo <> 'Desconocido'
          AND f.anio = p_anio
        GROUP BY d.tipo_dispositivo
        ORDER BY COUNT(*) DESC;

    END IF;
END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_paises(p_anio integer, p_zona character varying)
 RETURNS TABLE(puesto bigint, pais character varying, zona character varying, reproducciones bigint, visitantes bigint, conversiones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN

    IF p_anio IS NULL THEN

        -- Sin filtro de año: evitar JOIN con dim_fecha
        RETURN QUERY
        SELECT
            ROW_NUMBER() OVER (ORDER BY COUNT(*) DESC),
            u.pais,
            u.zona,
            COUNT(*)::bigint,
            COUNT(DISTINCT r.visitante_key)::bigint,
            SUM(r.conversiones)::bigint
        FROM fact_reproduccion r
        JOIN dim_ubicacion u
            ON r.ubicacion_key = u.ubicacion_key
        WHERE (p_zona IS NULL OR u.zona = p_zona)
        GROUP BY u.pais, u.zona
        ORDER BY COUNT(*) DESC;

    ELSE

        -- Con filtro de año: agrupar por país y visitante
        RETURN QUERY
        WITH por_pais_visitante AS MATERIALIZED (
            SELECT
                u.pais,
                u.zona,
                r.visitante_key,
                COUNT(*)::bigint AS total,
                SUM(r.conversiones)::bigint AS total_conversiones
            FROM fact_reproduccion r
            JOIN dim_ubicacion u
                ON r.ubicacion_key = u.ubicacion_key
            JOIN dim_fecha f
                ON r.fecha_key = f.fecha_key
            WHERE f.anio = p_anio
              AND (p_zona IS NULL OR u.zona = p_zona)
            GROUP BY u.pais, u.zona, r.visitante_key
        ),
        por_pais AS (
            SELECT
                x.pais,
                x.zona,
                SUM(x.total)::bigint AS total,
                COUNT(x.visitante_key)::bigint AS total_visitantes,
                SUM(x.total_conversiones)::bigint AS total_conversiones
            FROM por_pais_visitante x
            GROUP BY x.pais, x.zona
        )
        SELECT
            ROW_NUMBER() OVER (ORDER BY p.total DESC),
            p.pais,
            p.zona,
            p.total,
            p.total_visitantes,
            p.total_conversiones
        FROM por_pais p
        ORDER BY p.total DESC;

    END IF;

END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_paises_kpis(p_anio integer, p_zona character varying)
 RETURNS TABLE(paises bigint, reproducciones bigint, pais_top character varying)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NULL AND p_zona IS NULL THEN

        RETURN QUERY
        WITH por_pais AS MATERIALIZED (
            SELECT
                u.pais,
                COUNT(*) AS total
            FROM fact_reproduccion r
            JOIN dim_ubicacion u
                ON r.ubicacion_key = u.ubicacion_key
            JOIN dim_fecha f
                ON r.fecha_key = f.fecha_key
            GROUP BY u.pais
        )
        SELECT
            COUNT(*)::bigint,
            SUM(total)::bigint,
            (
                SELECT p.pais
                FROM por_pais p
                ORDER BY p.total DESC
                LIMIT 1
            )::varchar
        FROM por_pais;

    ELSE

        RETURN QUERY
        WITH por_pais AS MATERIALIZED (
            SELECT
                u.pais,
                COUNT(*) AS total
            FROM fact_reproduccion r
            JOIN dim_ubicacion u
                ON r.ubicacion_key = u.ubicacion_key
            JOIN dim_fecha f
                ON r.fecha_key = f.fecha_key
            WHERE (p_anio IS NULL OR f.anio = p_anio)
              AND (p_zona IS NULL OR u.zona = p_zona)
            GROUP BY u.pais
        )
        SELECT
            COUNT(*)::bigint,
            SUM(total)::bigint,
            (
                SELECT p.pais
                FROM por_pais p
                ORDER BY p.total DESC
                LIMIT 1
            )::varchar
        FROM por_pais;

    END IF;
END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_resumen_kpis()
 RETURNS TABLE(reproducciones bigint, horas numeric, visitantes bigint, conversiones bigint, leads bigint)
 LANGUAGE sql
 STABLE
AS $function$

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

$function$;


CREATE OR REPLACE FUNCTION public.fn_resumen_por_anio()
 RETURNS TABLE(anio text, reproducciones bigint, conversiones bigint)
 LANGUAGE sql
 STABLE
AS $function$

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

$function$;


CREATE OR REPLACE FUNCTION public.fn_segmentos()
 RETURNS TABLE(segmento character varying)
 LANGUAGE sql
 STABLE
AS $function$
SELECT DISTINCT c.segmento
FROM dim_cuenta c
WHERE c.segmento <> 'Desconocido'
ORDER BY c.segmento;
$function$;


CREATE OR REPLACE FUNCTION public.fn_tendencia_dia(p_anio integer)
 RETURNS TABLE(dia character varying, reproducciones bigint)
 LANGUAGE sql
 STABLE
AS $function$
    WITH por_fecha AS MATERIALIZED (
        SELECT
            fecha_key,
            COUNT(*) AS reproducciones
        FROM fact_reproduccion
        GROUP BY fecha_key
    )
    SELECT
        f.nombre_dia::varchar AS dia,
        SUM(p.reproducciones)::bigint AS reproducciones
    FROM por_fecha p
    JOIN dim_fecha f
        ON p.fecha_key = f.fecha_key
    WHERE (p_anio IS NULL OR f.anio = p_anio)
    GROUP BY f.dia_semana, f.nombre_dia
    ORDER BY f.dia_semana;
$function$;


CREATE OR REPLACE FUNCTION public.fn_tendencia_franja(p_anio integer)
 RETURNS TABLE(franja character varying, reproducciones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NOT NULL THEN

        RETURN QUERY
        SELECT
            h.franja,
            COUNT(*)::bigint
        FROM fact_reproduccion r
        JOIN dim_hora h
            ON r.hora_key = h.hora_key
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE f.anio = p_anio
        GROUP BY h.orden_franja, h.franja
        ORDER BY h.orden_franja;

    ELSE

        RETURN QUERY
        WITH por_fecha_hora AS MATERIALIZED (
            SELECT
                fecha_key,
                hora_key,
                COUNT(*) AS reproducciones
            FROM fact_reproduccion
            GROUP BY fecha_key, hora_key
        )
        SELECT
            h.franja,
            SUM(p.reproducciones)::bigint
        FROM por_fecha_hora p
        JOIN dim_fecha f
            ON p.fecha_key = f.fecha_key
        JOIN dim_hora h
            ON p.hora_key = h.hora_key
        GROUP BY h.orden_franja, h.franja
        ORDER BY h.orden_franja;

    END IF;
END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_tendencia_kpis(p_anio integer)
 RETURNS TABLE(reproducciones bigint, promedio_mes numeric, mejor_mes text)
 LANGUAGE sql
 STABLE
AS $function$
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
$function$;


CREATE OR REPLACE FUNCTION public.fn_tendencia_mes(p_anio integer)
 RETURNS TABLE(mes text, reproducciones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NULL THEN

        RETURN QUERY
        WITH por_fecha AS MATERIALIZED (
            SELECT
                r.fecha_key,
                COUNT(*) AS total
            FROM fact_reproduccion r
            GROUP BY r.fecha_key
        )
        SELECT
            f.anio_mes::text,
            SUM(p.total)::bigint
        FROM por_fecha p
        JOIN dim_fecha f
            ON p.fecha_key = f.fecha_key
        GROUP BY f.anio_mes
        ORDER BY f.anio_mes;

    ELSE

        RETURN QUERY
        SELECT
            f.anio_mes::text,
            COUNT(*)
        FROM fact_reproduccion r
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE f.anio = p_anio
        GROUP BY f.anio_mes
        ORDER BY f.anio_mes;

    END IF;
END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_tipos_media()
 RETURNS TABLE(tipo character varying)
 LANGUAGE sql
 STABLE
AS $function$
SELECT DISTINCT m.tipo
FROM dim_media m
WHERE m.categoria = 'Reproducible'
ORDER BY m.tipo;
$function$;


CREATE OR REPLACE FUNCTION public.fn_top_cuentas(p_anio integer, p_segmento character varying)
 RETURNS TABLE(puesto bigint, cuenta character varying, segmento character varying, reproducciones bigint, horas_vistas numeric, conversiones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN

    IF p_anio IS NULL THEN

        -- SIN FILTRO DE AÑO
        RETURN QUERY
        WITH por_cuenta AS MATERIALIZED (
            SELECT
                r.cuenta_key,
                COUNT(*) AS reproducciones,
                SUM(r.segundos_vistos) AS segundos_vistos,
                SUM(r.conversiones) AS conversiones
            FROM fact_reproduccion r
            GROUP BY r.cuenta_key
        )
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY SUM(p.reproducciones) DESC
            )::bigint,
            MAX(c.nombre)::varchar,
            MAX(c.segmento)::varchar,
            SUM(p.reproducciones)::bigint,
            ROUND(SUM(p.segundos_vistos) / 3600, 1),
            SUM(p.conversiones)::bigint
        FROM por_cuenta p
        JOIN dim_cuenta c
            ON p.cuenta_key = c.cuenta_key
        WHERE (
            p_segmento IS NULL
            OR c.segmento = p_segmento
        )
        GROUP BY c.cuenta_id
        ORDER BY SUM(p.reproducciones) DESC
        LIMIT 10;

    ELSE

        -- CON FILTRO DE AÑO
        RETURN QUERY
        SELECT
            ROW_NUMBER() OVER (
                ORDER BY COUNT(*) DESC
            )::bigint,
            MAX(c.nombre)::varchar,
            MAX(c.segmento)::varchar,
            COUNT(*)::bigint,
            ROUND(SUM(r.segundos_vistos) / 3600, 1),
            SUM(r.conversiones)::bigint
        FROM fact_reproduccion r
        JOIN dim_cuenta c
            ON r.cuenta_key = c.cuenta_key
        JOIN dim_fecha f
            ON r.fecha_key = f.fecha_key
        WHERE f.anio = p_anio
          AND (
              p_segmento IS NULL
              OR c.segmento = p_segmento
          )
        GROUP BY c.cuenta_id
        ORDER BY COUNT(*) DESC
        LIMIT 10;

    END IF;

END;
$function$;


CREATE OR REPLACE FUNCTION public.fn_top_videos(p_anio integer, p_tipo character varying)
 RETURNS TABLE(puesto bigint, video character varying, tipo character varying, reproducciones bigint, horas_vistas numeric, pct_visto_promedio numeric, conversiones bigint)
 LANGUAGE plpgsql
 STABLE
 SET work_mem TO '32MB'
AS $function$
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
$function$;


CREATE OR REPLACE FUNCTION public.fn_top_videos_kpis(p_anio integer, p_tipo character varying)
 RETURNS TABLE(reproducciones bigint, horas numeric, pct_completas numeric, conversiones bigint)
 LANGUAGE plpgsql
 STABLE
AS $function$
BEGIN
    IF p_anio IS NULL AND p_tipo IS NULL THEN

        -- Sin filtros: evitar JOIN innecesarios
        RETURN QUERY
        SELECT
            COUNT(*),
            ROUND(SUM(r.segundos_vistos) / 3600, 0),
            ROUND(AVG(r.es_completa) * 100, 1),
            SUM(r.conversiones)
        FROM fact_reproduccion r;

    ELSE

        -- Con filtros: conservar la consulta original
        RETURN QUERY
        SELECT
            COUNT(*),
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
$function$;


CREATE OR REPLACE FUNCTION public.fn_zonas()
 RETURNS TABLE(zona character varying)
 LANGUAGE sql
 STABLE
AS $function$
SELECT DISTINCT u.zona
FROM dim_ubicacion u
WHERE u.zona <> 'Desconocida'
ORDER BY u.zona;
$function$;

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

-- Mapa de calor: reproducciones por d├¡a de la semana y hora del d├¡a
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

-- % visto y % de reproducciones completas seg├║n la duraci├│n del video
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
-- de la m├ís corta a la m├ís larga
ORDER BY CASE m.rango_duracion
             WHEN '<1 min' THEN 1
             WHEN '1-5 min' THEN 2
             WHEN '5-15 min' THEN 3
             WHEN '>15 min' THEN 4
             END;
$$;



-- pruebas
-- SELECT * FROM fn_top_videos(2025, 'Video');
-- SELECT * FROM fn_top_videos(NULL, NULL);      -- todos los a├▒os y tipos
-- SELECT * FROM fn_tendencia_kpis(2026);
-- SELECT * FROM fn_paises(NULL, 'Latinoam├⌐rica');
-- SELECT * FROM fn_dispositivo_tipo(2024);
-- SELECT * FROM fn_top_cuentas(2025, 'Enterprise');
-- pruebas engagement
-- SELECT * FROM fn_engagement_kpis(NULL, NULL);
-- SELECT * FROM fn_engagement_calor(2025, 'Video');
-- SELECT * FROM fn_engagement_duracion(NULL, NULL);
