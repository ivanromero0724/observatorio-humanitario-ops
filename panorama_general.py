"""Panorama mensual con cinco mapas de magnitud relativa en las Américas.

Los colores interpolan el rango porcentual del valor reportado entre países
con registros para cada indicador y mes. No son niveles oficiales de alerta.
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

# Gradiente continuo de rangos relativos: verde → ámbar → rojo.
RAMP = ("#54A98B", "#E9BF66", "#D66C62")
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


def relative_scores(frame: pd.DataFrame) -> dict[str, float]:
    """Rango porcentual nacional; empates comparten color.

    La transformación es relativa a los países con observaciones en el
    último mes del indicador, no al número absoluto ni a la selección UI.
    Valores ausentes y negativos no forman parte del cálculo.
    """
    observed = frame[["iso3", "valor"]].copy()
    observed["valor"] = pd.to_numeric(observed["valor"], errors="coerce")
    observed = observed[observed["valor"].notna() & observed["valor"].ge(0)]
    if observed.empty:
        return {}
    if observed["valor"].nunique() == 1:
        scores = pd.Series(0.5, index=observed.index)
    else:
        ranks = observed["valor"].rank(method="average")
        scores = (ranks - 1) / (len(observed) - 1)
    return dict(zip(observed["iso3"], scores.astype(float)))


def _interpolate_color(score: float | None) -> str:
    """Interpolación RGB continua en una rampa verde/ámbar/roja."""
    if score is None or pd.isna(score):
        return NODATA
    score = max(0.0, min(1.0, float(score)))
    i, t = (0, score * 2) if score <= 0.5 else (1, (score - 0.5) * 2)
    lo = tuple(int(RAMP[i][j:j+2], 16) for j in (1, 3, 5))
    hi = tuple(int(RAMP[i+1][j:j+2], 16) for j in (1, 3, 5))
    rgb = [round(x + (y - x) * t) for x, y in zip(lo, hi)]
    return "#" + "".join(f"{value:02X}" for value in rgb)


def _legend_values(frame: pd.DataFrame) -> tuple[float, float, float] | None:
    """Mínimo, mediana y máximo de países con dato (ámbito regional)."""
    values = pd.to_numeric(frame["valor"], errors="coerce")
    values = values[values.notna() & values.ge(0)]
    if values.empty:
        return None
    return float(values.min()), float(values.median()), float(values.max())


def _scale_legend(frame: pd.DataFrame, unit: str):
    """Leyenda individual con valores reales de cada indicador y mes.

    Usa el mismo ámbito regional que relative_scores: el filtro de países
    cambia lo mostrado en el mapa, pero no los extremos de la escala.
    El centro de la rampa corresponde a la mediana (rango porcentual),
    no al promedio aritmético de mínimo y máximo.
    """
    data = _legend_values(frame)
    if data is None:
        st.caption("Sin valores reportados para construir la escala de este mapa.")
        return
    minimum, median, maximum = data
    start, mid, end = RAMP
    def number(v):
        return f"{v:,.0f}"

    if minimum == maximum:
        st.markdown(
            '<div style="display:flex;align-items:center;gap:8px;'
            'font-size:11px;color:#5C7284;margin:5px 0 12px">'
            f'<span style="width:11px;height:11px;border-radius:3px;'
            f'background:{mid}"></span>'
            f'<span>Único valor registrado en la región: '
            f'{number(minimum)} {html.escape(unit)}</span>'
            '</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div style="margin:5px 0 8px;font-size:11px;color:#5C7284">'
            f'<div style="font-weight:600;margin-bottom:5px">'
            f'Escala regional · {html.escape(unit)}</div>'
            f'<div style="height:10px;width:100%;border-radius:8px;'
            f'background:linear-gradient(to right,{start} 0%,'
            f'{mid} 50%,{end} 100%)"></div>'
            '<div style="display:flex;justify-content:space-between;'
            'gap:6px;margin-top:5px;font-variant-numeric:tabular-nums">'
            f'<span>Mín. {number(minimum)}</span>'
            f'<span>Mediana {number(median)}</span>'
            f'<span>Máx. {number(maximum)}</span>'
            '</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div style="display:flex;align-items:center;gap:5px;'
        'font-size:11px;color:#5C7284;margin:0 0 7px">'
        f'<span style="width:10px;height:10px;background:{NODATA};'
        'border:1px solid #B9C5D0;border-radius:2px"></span>'
        '<span>Sin dato</span></div>',
        unsafe_allow_html=True,
    )


def _map(frame: pd.DataFrame, selected: set[str], scores, chart_key: str):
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
        score = scores.get(row["ISO_CC"])
        color = _interpolate_color(score)
        name = row["pais"] if pd.notna(row["pais"]) else row["COUNTRY"]
        label = f"{float(val):,.0f}" if pd.notna(val) else "Sin dato reportado"
        coords_x, coords_y = [], []
        for polygon in _parts(row.geometry):
            x, y = polygon.exterior.xy
            coords_x.extend(list(x)+[None])
            coords_y.extend(list(y)+[None])
        if not coords_x:
            continue
        tip = f"<b>{html.escape(str(name))}</b><br>Valor: {label}"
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
        scores = relative_scores(frame)
        within = frame[frame["iso3"].isin(selected)]
        count = int(within["valor"].notna().sum())
        specs.append((kind,metric,heading,source,frame,last,scores,count,within))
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
            kind,metric,heading,source,frame,last,scores,count,within=item
            with col:
                with card(heading,
                          f"Último mes con registros: {last} · {count}/{len(selected)} países",
                          source, height=H):
                    _map(frame, selected, scores,
                         chart_key=f"panorama_{kind}_{metric}")
                    _scale_legend(frame, "muertes reportadas"
                                  if metric == "muertes_reportadas" else "eventos")
    st.caption(
        "Referencia temporal: el último mes publicado se identifica por indicador. "
        "Los cinco mapas pueden corresponder a meses distintos. "
        "Los países con información faltante no se clasifican como valores bajos. "
        "Fuente: OCHA HDX HAPI/ACLED; IDMC Internal Displacement Updates."
    )
