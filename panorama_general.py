"""Panorama mensual con cinco mapas de magnitud relativa en las Américas.

Los colores corresponden a tres clases discretas calculadas con los terciles
de los valores nacionales reportados por indicador y mes. No son alertas.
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

# Colores discretos por tercil, no gradiente continuo.
CLASSES = {
    "Baja": "#54A98B",
    "Media": "#E9BF66",
    "Alta": "#D66C62",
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
    ("idu", "actualizaciones", "Desplazamiento reciente · eventos IDU",
     "IDMC IDU · eventos de desplazamiento identificados"),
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
    """Cortes P33 y P67 con todos los países que reportaron este mes.

    El filtro de países solo cambia la vista del mapa, no sus umbrales.
    Si muchos países comparten el valor de corte pueden quedar clases vacías.
    """
    values = pd.to_numeric(frame["valor"], errors="coerce")
    values = values[values.notna() & values.ge(0)]
    if values.empty:
        return None
    q1, q2 = values.quantile([1/3, 2/3]).tolist()
    return float(q1), float(q2)


def _classify(value: float, breaks: tuple[float, float] | None) -> str | None:
    """Cada valor (incluidos los empates) pertenece a una sola clase."""
    if breaks is None or pd.isna(value) or float(value) < 0:
        return None
    low, high = breaks
    if low == high and float(value) == low:
        return "Baja"
    if float(value) <= low:
        return "Baja"
    if float(value) <= high:
        return "Media"
    return "Alta"


def _class_ranges(frame: pd.DataFrame) -> list[tuple[str, float, float]]:
    """Rangos mínimo–máximo observados de cada tercil existente."""
    breaks = _tercile_breaks(frame)
    if breaks is None:
        return []
    values = pd.to_numeric(frame["valor"], errors="coerce")
    class_values = {name: [] for name in CLASSES}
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
    """Leyenda independiente, con clases discretas y rangos reales."""
    ranges = _class_ranges(frame)
    if not ranges:
        st.caption("Sin valores reportados para construir la escala de este mapa.")
        return
    blocks = []
    for label, minimum, maximum in ranges:
        values = (_format_number(minimum) if minimum == maximum
                  else f"{_format_number(minimum)}–{_format_number(maximum)}")
        color = CLASSES[label]
        blocks.append(
            '<div style="flex:1 1 0;min-width:68px">'
            f'<div style="height:10px;background:{color};border-radius:3px"></div>'
            f'<div style="margin-top:4px;font-weight:600">{label}</div>'
            f'<div style="font-variant-numeric:tabular-nums">{values}</div>'
            '</div>'
        )
    st.markdown(
        '<div style="margin:5px 0 9px;font-size:11px;color:#5C7284">'
        f'<div style="font-weight:600;margin-bottom:6px">'
        f'Escala regional · {html.escape(unit)} (terciles)</div>'
        '<div style="display:flex;gap:7px;flex-wrap:wrap">'
        + "".join(blocks) + '</div>'
        '<div style="display:flex;align-items:center;gap:5px;margin-top:8px">'
        f'<span style="width:10px;height:10px;background:{NODATA};'
        'border:1px solid #B9C5D0;border-radius:2px"></span>'
        '<span>Sin dato</span></div></div>',
        unsafe_allow_html=True,
    )


def _map(frame: pd.DataFrame, selected: set[str], breaks, chart_key: str):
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
        label = f"{float(val):,.0f}" if pd.notna(val) else "Sin dato reportado"
        coords_x, coords_y = [], []
        for polygon in _parts(row.geometry):
            x, y = polygon.exterior.xy
            coords_x.extend(list(x)+[None])
            coords_y.extend(list(y)+[None])
        if not coords_x:
            continue
        tip = (f"<b>{html.escape(str(name))}</b><br>Valor: {label}"
               + (f"<br>Clase: {level}" if level else ""))
        fig.add_trace(go.Scatter(
            x=coords_x, y=coords_y, mode="lines", fill="toself",
            fillcolor=color, line=dict(color="#FFFFFF", width=.7),
            hoveron="fills", hoverinfo="text", hovertemplate=tip+"<extra></extra>",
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


def panorama_page(D, selected, names=None):
    title("01 / PANORAMA GENERAL", "Panorama regional de eventos",
          "Cinco mapas descriptivos del último mes con registros por indicador.")
    st.caption(
        "Los eventos de violencia política y violencia contra civiles pueden "
        "solaparse en la fuente; no se suman. Las muertes son estimaciones "
        "asociadas a eventos. IDMC IDU cuenta eventos de desplazamiento, "
        "**no personas desplazadas**; su cobertura es parcial. El último mes "
        "de IDU se refiere al inicio registrado del evento y puede diferir "
        "del mes de publicación de la actualización."
    )
    specs=[]
    for kind, metric, heading, source in MAPS:
        frame, last = monthly_frame(D, kind, metric)
        breaks = _tercile_breaks(frame)
        within = frame[frame["iso3"].isin(selected)]
        count = int(within["valor"].notna().sum())
        specs.append((kind,metric,heading,source,frame,last,breaks,count,within))
    metric_strip([
        (str(sum(s[7] > 0 for s in specs)), "MAPAS CON DATOS",
         "De cinco indicadores mensuales"),
        (str(len(selected)), "PAÍSES EN EL ÁMBITO",
         "Subregión y país seleccionados"),
        ("5", "INDICADORES",
         "Cuatro ACLED/HAPI y uno IDMC IDU"),
    ])
    for i in range(0, len(specs), 2):
        cols = st.columns(2, gap="medium")
        for col, item in zip(cols, specs[i:i+2]):
            kind,metric,heading,source,frame,last,breaks,count,within=item
            with col:
                with card(heading,
                          f"Último mes con registros: {last} · {count}/{len(selected)} países",
                          source, height=H):
                    _map(frame, selected, breaks,
                         chart_key=f"panorama_{kind}_{metric}")
                    _scale_legend(frame, "muertes reportadas"
                                  if metric == "muertes_reportadas" else "eventos")
    st.caption(
        "Referencia temporal: el último mes publicado se identifica por indicador. "
        "Los cinco mapas pueden corresponder a meses distintos. "
        "Los países con información faltante no se clasifican como valores bajos. "
        "Fuente: OCHA HDX HAPI/ACLED; IDMC Internal Displacement Updates."
    )
