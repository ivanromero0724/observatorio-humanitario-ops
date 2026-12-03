"""Vistas UNODC de violencia sexual, trata de personas e incautaciones.

Snapshots transformados de los tres Excel aportados. Último dato disponible
por país/indicador, sin sustituir no-reportes por cero ni sumar subtipos.
"""
from __future__ import annotations

import pandas as pd
import streamlit as st

from observatorio_v2 import filtered
from observatorio_v4 import info_missing, plot, table, fmt
from graficos import rank_bars
from mapa_coe import pa_map
from panel_coe import card, table_card
from tarjetas_resumen import metric_strip

H = 430
SOURCES = {
    "Delitos sexuales": {
        "dataset": "unodc_cts",
        "types": {
            "SEXUAL_VIOLENCE": "Violencia sexual registrada",
            "RAPE": "Violación",
            "SEXUAL_ASSAULT": "Agresión sexual",
            "OTHER_SEXUAL": "Otros actos de violencia sexual",
        },
        "unit": "Tasa por 100,000 habitantes",
        "source": "UNODC · UN-CTS · corte septiembre 2026",
        "url": "https://data.unodc.org/",
        "introduction": (
            "Registros administrativos nacionales reportados a UNODC a través "
            "del cuestionario UN-CTS. Se muestra la tasa publicada por 100,000 "
            "habitantes (sexo y edad total), por categoría de delito. "
            "No es una estimación de todos los casos ocurridos: el subregistro, "
            "la legislación y los procedimientos de denuncia cambian entre países. "
            "Las categorías pueden ser parte del total; no deben sumarse."
        ),
    },
    "Trata de personas": {
        "dataset": "unodc_glotip",
        "types": {"TRAFFICKING_TOTAL": "Víctimas de trata detectadas"},
        "unit": "Víctimas detectadas",
        "source": "UNODC · GLOTIP · corte octubre 2025",
        "url": "https://data.unodc.org/",
        "introduction": (
            "Personas identificadas por autoridades nacionales como víctimas "
            "de trata de personas, según GLOTIP. No mide el total de víctimas "
            "existentes ni la prevalencia del delito: depende de la detección, "
            "denuncia y capacidades institucionales. No confundir con el "
            "tráfico ilícito de migrantes. La edición disponible llega hasta "
            "2023 en parte de los países."
        ),
    },
    "Incautaciones de drogas": {
        "dataset": "unodc_seizures",
        "types": {
            "COCAINE": "Clorhidrato de cocaína",
            "CANNABIS": "Hierba de cannabis",
            "HEROIN": "Heroína",
            "METHAMPHETAMINE": "Metanfetamina",
        },
        "unit": "Kilogramos",
        "source": "UNODC · Drug seizures · 2015–2024",
        "url": "https://data.unodc.org/",
        "introduction": (
            "Cantidades de sustancias específicas incautadas, expresadas "
            "en kilogramos por país y año, reportadas a UNODC. Las sustancias "
            "se analizan por separado: no se mezclan presentaciones, "
            "grupos ni cifras totales para evitar doble conteo. "
            "Más incautaciones no significan necesariamente mayor consumo "
            "o tráfico; también dependen del control y del reporte oficial."
        ),
    },
}


def unodc_tab(D: dict, selected: set[str]) -> None:
    sections=list(SOURCES)
    topic=st.segmented_control("Fuente temática",sections,default=sections[0],
                               key="op_unodc_topic",width="content",
                               label_visibility="collapsed")
    topic=topic or sections[0]
    cfg=SOURCES[topic]
    st.markdown("#### " + topic)
    st.caption(cfg["introduction"])
    raw=D.get(cfg["dataset"],pd.DataFrame())
    if raw is None or raw.empty:
        info_missing(cfg["source"])
        return
    options=[k for k in cfg["types"] if k in set(raw["tipo"].dropna())]
    if not options:
        info_missing("categorías disponibles de UNODC")
        return
    choice=st.selectbox("Indicador",options,
                        format_func=lambda k:cfg["types"][k],
                        key="op_unodc_indicator_"+cfg["dataset"])
    source=filtered(raw,selected).copy()
    source=source[source["tipo"].eq(choice)].copy()
    source["valor"]=pd.to_numeric(source["valor"],errors="coerce")
    source["anio"]=pd.to_numeric(source["anio"],errors="coerce")
    source=source.dropna(subset=["valor","anio"]).sort_values("anio")
    source=source.drop_duplicates("iso3",keep="last")
    if source.empty:
        info_missing("observaciones de UNODC en el ámbito seleccionado")
        st.caption("Sin registro no significa ausencia del fenómeno.")
        return
    source["anio"]=source["anio"].astype(int)
    metric_strip([
        (f"{source['iso3'].nunique()}/{len(selected)}","PAÍSES CON DATOS",
         cfg["source"]),
        (f"{int(source['anio'].min())}–{int(source['anio'].max())}",
         "AÑOS DE REFERENCIA","Último registro por país"),
        (cfg["unit"].split(" ")[0],"UNIDAD",
         cfg["unit"]),
    ])
    st.caption(
        "Se muestra la observación más reciente disponible para cada país. "
        "Las fechas varían entre países; las comparaciones son descriptivas "
        "y no implican el mismo año. Países sin dato en gris, no valor cero."
    )
    a,b=st.columns(2,gap="medium")
    with a:
        with card("Distribución geográfica",
                  cfg["types"][choice]+" · último registro por país",
                  cfg["source"],height=H):
            pa_map(source[["iso3","pais","valor"]], "events",
                   cfg["types"][choice],height=365,unit=cfg["unit"])
    with b:
        with card("Países con mayores valores registrados",
                  "Última observación disponible · años variables.",
                  cfg["source"],height=H):
            plot(rank_bars(source,label="pais",value="valor",
                           formats=".1f" if topic=="Delitos sexuales" else ".0f",
                           units=cfg["unit"],limit=13),height=365)
    with st.expander("Ver datos y año de cada país"):
        table(source.sort_values("valor",ascending=False),
              columns=["pais","anio","valor"],height=390,
              labels={"pais":"País","anio":"Año","valor":cfg["unit"]})
    st.caption("Fuente: "+cfg["source"]+" · "+cfg["url"]+
               ". Corte nacional seleccionado del archivo proporcionado, "
               "con código ISO3 y transformación de último dato por país.")
