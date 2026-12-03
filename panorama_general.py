"""Panorama mensual con cinco mapas de magnitud relativa en las Américas.

El valor cero se representa en verde y los valores positivos se agrupan
en tres terciles discretos: amarillo, naranja y rojo. No son alertas.
"""
from __future__ import annotations

import html
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from observatorio_v2 import filtered
from observatorio_v5 import title
from panel_coe import card
from mapa_coe import _parts, NODATA
from ui_ops import geography
from estilo_coe import BORDER, TEXT, FONT
from tarjetas_resumen import metric_strip

# Cero en verde, positivos divididos en tres terciles discretos.
CLASSES = {
    "Cero": "#54A98B",
    "Bajo": "#F0CA5C",
    "Medio": "#EC9650",
    "Alto": "#D66C62",
}
H = 435

MAPS = [
    ("political_violence", "eventos", "Violencia política · eventos",
     "ACLED vía OCHA HAPI · eventos"),
    ("political_violence", "muertes_reportadas", "Violencia política · muertes",
     "ACLED vía OCHA HAPI · fallecimientos estimados"),
    ("civilian_targeting", "eventos", "Violencia contra civiles · eventos",
     "ACLED vía OCHA HAPI · eventos"),
    ("demonstration", "eventos", "Manifestaciones · eventos",
     "ACLED vía OCHA HAPI · eventos"),
    ("idu", "actualizaciones", "Desplazamiento interno · eventos recientes",
     "Centro de Monitoreo del Desplazamiento Interno (IDMC) · IDU"),
]


def monthly_frame(D, kind, metric):
    """Conservar país-mes con observación; ausente se mantiene como NaN."""
    countries = D["countries"][["iso3", "pais"]].drop_duplicates("iso3").copy()
    source = D.get("idu" if kind == "idu" else "conflict", pd.DataFrame())
    if source.empty or metric not in source:
        countries["valor"] = np.nan
        return countries, "sin datos"
    sub = source.copy() if kind == "idu" else source[source["tipo_evento"].eq(kind)].copy()
    if sub.empty:
        countries["valor"] = np.nan
        return countries, "sin datos"
    sub["periodo"] = sub["periodo"].astype(str)
    sub = sub[sub["periodo"].str.fullmatch(r"\d{4}-\d{2}")].copy()
    sub[metric] = pd.to_numeric(sub[metric], errors="coerce")
    sub = sub.dropna(subset=[metric])
    if sub.empty:
        countries["valor"] = np.nan
        return countries, "sin datos"
    last = str(sub["periodo"].max())
    current = sub[sub["periodo"].eq(last)].groupby("iso3", as_index=False)[metric].sum(min_count=1)
    current = current.rename(columns={metric: "valor"})
    return countries.merge(current, on="iso3", how="left"), last


def _tercile_breaks(frame: pd.DataFrame) -> tuple[float, float] | None:
    """Cortes P33 y P67 exclusivamente de los valores positivos publicados.

    El cero es una categoría independiente; los países ausentes nunca
    participan en el cálculo. El filtro territorial no altera los terciles.
    """
    values = pd.to_numeric(frame["valor"], errors="coerce")
    values = values[values.notna() & values.gt(0)]
    if values.empty:
        return None
    q1, q2 = values.quantile([1/3, 2/3]).tolist()
    return float(q1), float(q2)


def _classify(value: float, breaks: tuple[float, float] | None) -> str | None:
    """Cada valor (incluidos los empates) pertenece a una sola clase."""
    if pd.isna(value) or float(value) < 0:
        return None
    if float(value) == 0:
        return "Cero"
    if breaks is None:
        return None
    low, high = breaks
    if float(value) <= low:
        return "Bajo"
    if float(value) <= high:
        return "Medio"
    return "Alto"


def _class_ranges(frame: pd.DataFrame) -> list[tuple[str, float, float]]:
    """Cero como referencia; rangos observados de las clases positivas."""
    breaks = _tercile_breaks(frame)
    values = pd.to_numeric(frame["valor"], errors="coerce")
    if not values.notna().any() or not values.ge(0).any():
        return []
    class_values = {name: [] for name in CLASSES}
    # Verde siempre representa 0 aunque ningún país registre cero en ese mes.
    class_values["Cero"].append(0.0)
    for value in values:
        label = _classify(value, breaks)
        if label is not None:
            class_values[label].append(float(value))
    return [
        (name, min(group), max(group))
        for name, group in class_values.items() if group
    ]


def _format_number(value: float) -> str:
    return f"{value:,.0f}" if float(value).is_integer() else f"{value:,.1f}"


def _scale_legend(frame: pd.DataFrame, unit: str):
    """Cinco muestras iguales alineadas a la izquierda, con Sin dato primero."""
    ranges = _class_ranges(frame)
    if not ranges:
        st.caption("Sin valores reportados para construir la escala de este mapa.")
        return

    def block(label: str, color: str, values: str) -> str:
        return (
            '<div style="flex:0 0 76px;width:76px;min-width:0;text-align:left">'
            f'<div style="width:38px;height:8px;background:{color};'
            'border-radius:2px"></div>'
            f'<div style="margin-top:4px;font-weight:600">{label}</div>'
            f'<div style="font-variant-numeric:tabular-nums">{values}</div>'
            '</div>'
        )

    # Misma longitud, altura y posición de las barras de color.
    blocks = [block("Sin dato", NODATA, "—")]
    for label, minimum, maximum in ranges:
        values = (_format_number(minimum) if minimum == maximum
                  else f"{_format_number(minimum)}–{_format_number(maximum)}")
        blocks.append(block(label, CLASSES[label], values))
    st.markdown(
        '<div style="margin:5px 0 9px;font-size:11px;color:#5C7284;'
        'max-width:430px;text-align:left">'
        f'<div style="font-weight:600;margin-bottom:6px">'
        f'{html.escape(unit)}</div>'
        '<div style="display:flex;justify-content:flex-start;gap:6px;'
        'flex-wrap:wrap;max-width:430px">'
        + "".join(blocks) + '</div></div>',
        unsafe_allow_html=True,
    )


def _country_tooltip(name: str, value: float, unit: str, level: str | None) -> str:
    """Nombre y cifra real al pasar el cursor sobre el país o su borde."""
    name = html.escape(str(name))
    if pd.isna(value):
        return f"<b>{name}</b><br>{html.escape(unit)}: Sin dato"
    label = _format_number(float(value))
    tip = f"<b>{name}</b><br>{html.escape(unit)}: {label}"
    if level is not None:
        tip += f"<br>Categoría: {html.escape(level)}"
    return tip


def _map(frame: pd.DataFrame, selected: set[str], breaks, chart_key: str,
         unit: str):
    geo = geography()
    if geo is None or geo.empty:
        st.info("No se dispone de geometría nacional.")
        return
    plot_frame = frame[frame["iso3"].isin(selected)].copy()
    geo = geo.merge(plot_frame[["iso3", "pais", "valor"]],
                    left_on="ISO_CC", right_on="iso3", how="left")
    fig = go.Figure()
    for _, row in geo.iterrows():
        val = row["valor"]
        level = _classify(val, breaks)
        color = CLASSES.get(level, NODATA)
        name = row["pais"] if pd.notna(row["pais"]) else row["COUNTRY"]
        coords_x, coords_y = [], []
        for polygon in _parts(row.geometry):
            x, y = polygon.exterior.xy
            coords_x.extend(list(x)+[None])
            coords_y.extend(list(y)+[None])
        if not coords_x:
            continue
        tip = _country_tooltip(name, val, unit, level)
        fig.add_trace(go.Scatter(
            x=coords_x, y=coords_y, mode="lines", fill="toself",
            fillcolor=color, line=dict(color="#FFFFFF", width=.7),
            hoveron="points+fills", hoverinfo="text",
            text=tip, hovertemplate=tip+"<extra></extra>",
            showlegend=False, name=str(name)))
    fig.update_xaxes(range=[-175, -24], fixedrange=True, visible=False,
                     showgrid=False, zeroline=False, constrain="domain")
    fig.update_yaxes(range=[-64, 85], fixedrange=True, visible=False,
                     showgrid=False, zeroline=False, scaleanchor="x",
                     scaleratio=1, constrain="domain")
    fig.update_layout(
        height=316, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family=FONT, size=11, color=TEXT),
        margin=dict(l=1, r=1, t=2, b=2), dragmode=False,
        hovermode="closest", showlegend=False,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=BORDER,
                        font=dict(family=FONT, color=TEXT, size=10)),
    )
    st.plotly_chart(fig, width="stretch", key=chart_key,
                    config={"displayModeBar": False, "scrollZoom": False})


MESES_ES = (
    "Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio",
    "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre",
)


def _month_label(period: str) -> str:
    """Convierte YYYY-MM en «Mes Año» sin depender de la configuración regional."""
    try:
        year, month = str(period).split("-")
        if len(year) == 4 and len(month) == 2 and year.isdigit():
            number = int(month)
            if 1 <= number <= 12:
                return f"{MESES_ES[number - 1]} {year}"
    except ValueError:
        pass
    return str(period)


def panorama_page(D, selected, names=None):
    title("01 / PANORAMA GENERAL", "Panorama regional de eventos",
          "Monitoreo mensual de violencia y desplazamiento interno en las Américas, "
          "con los datos más recientes disponibles.")
    st.caption(
        "Los registros de violencia política, manifestaciones y violencia contra "
        "civiles proceden de **Armed Conflict Location & Event Data (ACLED)**. "
        "Los eventos recientes de desplazamiento interno se obtienen de las "
        "**Actualizaciones de Desplazamiento Interno (IDU)** del "
        "**Centro de Monitoreo del Desplazamiento Interno (IDMC)**. "
        "Cada mapa muestra las cifras nacionales correspondientes a su indicador."
    )
    specs=[]
    for kind, metric, heading, source in MAPS:
        frame, last = monthly_frame(D, kind, metric)
        breaks = _tercile_breaks(frame)
        within = frame[frame["iso3"].isin(selected)]
        count = int(within["valor"].notna().sum())
        specs.append((kind,metric,heading,source,frame,last,breaks,count,within))
    periodos = sorted({
        item[5] for item in specs
        if item[5] != "sin datos" and item[5] and item[7] > 0
    })
    mes_monitoreado = _month_label(periodos[-1]) if periodos else "Sin datos"
    metric_strip([
        (mes_monitoreado, "MONITOREO MÁS RECIENTE",
         "Último mes disponible entre los indicadores"),
        (str(len(selected)), "PAÍSES EN EL ÁMBITO",
         "Subregión y país seleccionados"),
        ("5", "INDICADORES",
         "Violencia política, manifestaciones y desplazamiento interno"),
    ])
    for i in range(0, len(specs), 2):
        cols = st.columns(2, gap="medium")
        for col, item in zip(cols, specs[i:i+2]):
            kind,metric,heading,source,frame,last,breaks,count,within=item
            with col:
                with card(heading,
                          f"Monitoreo mensual · {_month_label(last)} · {count}/{len(selected)} países con datos",
                          source, height=H):
                    unit = "Muertes" if metric == "muertes_reportadas" else "Eventos"
                    _map(frame, selected, breaks,
                         chart_key=f"panorama_{kind}_{metric}", unit=unit)
                    _scale_legend(frame, unit)
