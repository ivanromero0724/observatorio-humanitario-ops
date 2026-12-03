"""Guía editorial de las fuentes efectivamente utilizadas por el Observatorio.

Distingue instituciones que producen indicadores de plataformas que los
distribuyen. Las descripciones corresponden a las vistas conectadas en app.py.
"""
from __future__ import annotations

import streamlit as st


# Nombre, significado, aportación específica a las visualizaciones, enlace.
FUENTES = {
    "Violencia y seguridad": [
        (
            "ACLED",
            "Armed Conflict Location & Event Data",
            "Registra acontecimientos de violencia política y manifestaciones. "
            "El Observatorio presenta eventos, fallecimientos reportados y "
            "violencia dirigida contra civiles por país y mes. También incorpora "
            "el **ACLED Conflict Index 2025**, que clasifica países según "
            "letalidad, difusión territorial, peligro para civiles y "
            "fragmentación de actores armados.",
            "https://acleddata.com/",
        ),
        (
            "ACAPS",
            "Nombre institucional; originalmente Assessment Capacities Project",
            "Organización independiente de análisis humanitario. Se utilizan "
            "sus evaluaciones de **severidad de crisis** y **restricciones de "
            "acceso humanitario**, incluidas barreras para llegar a las "
            "poblaciones y para operar sobre el terreno.",
            "https://www.acaps.org/en/data",
        ),
        (
            "AWSD",
            "Aid Worker Security Database — Base de Datos de Seguridad "
            "de Trabajadores Humanitarios",
            "Registra incidentes graves de seguridad que afectan al personal "
            "humanitario. El tablero muestra incidentes y trabajadores "
            "fallecidos, heridos o secuestrados, con comparación por país y año.",
            "https://www.aidworkersecurity.org/",
        ),
        (
            "UNODC",
            "United Nations Office on Drugs and Crime — Oficina de las "
            "Naciones Unidas contra la Droga y el Delito",
            "Se integran tres conjuntos: **UN-CTS** (*United Nations Survey "
            "of Crime Trends and Operations of Criminal Justice Systems*), "
            "que aporta tasas registradas de violencia sexual, violación "
            "y agresión sexual por 100.000 habitantes; "
            "**GLOTIP**, *Global Report on Trafficking in Persons* "
            "(víctimas de trata identificadas por las autoridades); y "
            "**estadísticas de incautaciones**, expresadas en kilogramos "
            "por sustancia.",
            "https://data.unodc.org/",
        ),
    ],
    "Movilidad y desplazamiento": [
        (
            "IDMC",
            "Internal Displacement Monitoring Centre — Centro de Monitoreo "
            "del Desplazamiento Interno",
            "La **GIDD** (*Global Internal Displacement Database*) contiene "
            "estimaciones anuales de nuevos desplazamientos y de personas "
            "desplazadas al cierre del año. Las **IDU** (*Internal "
            "Displacement Updates*) documentan eventos recientes; en este "
            "tablero se presenta su **número de eventos** por país y mes "
            "de inicio.",
            "https://www.internal-displacement.org/",
        ),
        (
            "ACNUR / UNHCR",
            "Alto Comisionado de las Naciones Unidas para los Refugiados / "
            "United Nations High Commissioner for Refugees",
            "Se muestran cifras de población refugiada, solicitante de asilo "
            "y otros grupos de interés en **países de acogida**, diferenciando "
            "las categorías de población y los años de referencia.",
            "https://refugeedata.unhcr.org/",
        ),
        (
            "OIM / DTM",
            "Organización Internacional para las Migraciones / "
            "Displacement Tracking Matrix — Matriz de Seguimiento "
            "del Desplazamiento",
            "Presenta resultados de operaciones y rondas de seguimiento "
            "sobre movilidad y desplazamiento, con cifras de población "
            "desplazada registradas en las operaciones disponibles.",
            "https://dtm.iom.int/",
        ),
    ],
    "Riesgo, salud y sociedad": [
        (
            "INFORM Risk",
            "Modelo internacional de evaluación de riesgo humanitario "
            "(INFORM, Index for Risk Management)",
            "Índice compuesto de riesgo de crisis que integra "
            "**amenazas y exposición**, **vulnerabilidad** y "
            "**falta de capacidad de afrontamiento**. El tablero muestra "
            "la puntuación nacional (0–10) y sus tres componentes.",
            "https://drmkc.jrc.ec.europa.eu/inform-index",
        ),
        (
            "OPS / OMS",
            "Organización Panamericana de la Salud / "
            "Organización Mundial de la Salud",
            "Los **Indicadores Básicos de Salud** aportan datos nacionales "
            "de personal médico y de enfermería, camas hospitalarias y "
            "cobertura de vacunación. También se consultan indicadores "
            "de contexto social como Gini, escolaridad y mortalidad "
            "por homicidios.",
            "https://opendata.paho.org/es/indicadores-basicos/descarga-datos",
        ),
        (
            "OPHI / IPM (MPI)",
            "Oxford Poverty and Human Development Initiative / "
            "Índice de Pobreza Multidimensional "
            "(*Multidimensional Poverty Index*)",
            "Aporta la **incidencia de pobreza multidimensional**: "
            "porcentaje de la población identificada como pobre según "
            "privaciones simultáneas. Se incorpora en "
            "**Determinantes sociales**, con el año propio de cada país.",
            "https://ophi.org.uk/",
        ),
        (
            "IPC",
            "Integrated Food Security Phase Classification — "
            "Clasificación Integrada de las Fases de la Seguridad Alimentaria",
            "Proporciona estimaciones de población por fase de inseguridad "
            "alimentaria, de la fase 1 (mínima) a la fase 5 "
            "(catástrofe/hambruna), según las evaluaciones disponibles.",
            "https://www.ipcinfo.org/",
        ),
    ],
    "Necesidades y respuesta": [
        (
            "OCHA / PiN",
            "Oficina de las Naciones Unidas para la Coordinación "
            "de Asuntos Humanitarios / People in Need "
            "— Personas en Necesidad",
            "Las estimaciones **PiN intersectoriales** describen la "
            "población que requiere asistencia humanitaria en general. "
            "Las estimaciones **sectoriales** presentan necesidades "
            "en ámbitos como salud, protección o nutrición.",
            "https://www.unocha.org/",
        ),
        (
            "OCHA / 3W",
            "Who does What, Where — Quién hace qué y dónde",
            "Registros de **presencia operativa humanitaria**. "
            "El tablero muestra organizaciones reportadas por sector, "
            "país y fecha de corte, para explorar dónde se concentra "
            "la actividad institucional.",
            "https://www.unocha.org/",
        ),
        (
            "ReliefWeb",
            "Servicio de información humanitaria de OCHA",
            "Reúne informes, evaluaciones y actualizaciones humanitarias. "
            "En los **perfiles por país** se incluyen referencias a "
            "publicaciones recientes, con fecha y enlace al documento.",
            "https://reliefweb.int/updates",
        ),
        (
            "HDX / HAPI",
            "Humanitarian Data Exchange / Humanitarian API",
            "**HDX** es la plataforma de intercambio de datos humanitarios "
            "de OCHA; **HAPI** permite consultar conjuntos de indicadores "
            "homogeneizados. En el Observatorio se emplea para acceder "
            "a datos de ACLED, INFORM, ACNUR, OPHI, IPC, PiN y 3W. "
            "La entidad que origina cada indicador se mantiene "
            "identificada en sus gráficos.",
            "https://hapi.humdata.org/docs",
        ),
    ],
}


def guia_fuentes():
    """Referencia legible y consultable en las cuatro secciones del tablero."""
    with st.expander("Fuentes de información: siglas, indicadores y alcance"):
        st.markdown(
            "Esta guía presenta las **organizaciones y bases de datos** "
            "que sustentan las visualizaciones del Observatorio. "
            "Selecciona un tema para conocer qué significa cada sigla, "
            "qué mide y dónde consultar su fuente original. Algunas "
            "bases se distribuyen mediante **OCHA HAPI**, que reúne "
            "indicadores elaborados por distintas instituciones."
        )
        tabs = st.tabs(list(FUENTES))
        for tab, (_, items) in zip(tabs, FUENTES.items()):
            with tab:
                for idx, (sigla, expansion, contenido, enlace) in enumerate(items):
                    st.markdown(
                        f"**{sigla}** — {expansion}\n\n"
                        f"{contenido}  \n"
                        f"[Consultar fuente]({enlace})"
                    )
                    if idx < len(items) - 1:
                        st.divider()
