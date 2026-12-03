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



# Tipo de institución, pertenencia o vínculo efectivo con entidades mayores.
# "Vinculación" no implica que todas estas entidades pertenezcan a la ONU:
# algunas son ONG independientes, grupos universitarios o alianzas.
VINCULACIONES = {
    "ACLED": (
        "Organización de investigación independiente y sin fines de lucro, "
        "registrada en Estados Unidos; no es un organismo de Naciones Unidas."
    ),
    "ACAPS": (
        "Organización independiente y sin fines de lucro dedicada al análisis "
        "humanitario; no forma parte del sistema de Naciones Unidas."
    ),
    "AWSD": (
        "Proyecto de **Humanitarian Outcomes**, organización independiente "
        "especializada en investigación y análisis del sector humanitario."
    ),
    "UNODC": (
        "Oficina de la **Organización de las Naciones Unidas (ONU)**."
    ),
    "IDMC": (
        "Centro que forma parte del **Consejo Noruego para Refugiados "
        "(NRC)**, organización humanitaria independiente."
    ),
    "ACNUR / UNHCR": (
        "Organismo de la **Organización de las Naciones Unidas (ONU)** "
        "dedicado a la protección de las personas refugiadas."
    ),
    "OIM / DTM": (
        "La **Organización Internacional para las Migraciones (OIM)** es "
        "una organización intergubernamental vinculada al sistema de "
        "**Naciones Unidas** como organización conexa; DTM es una "
        "herramienta de seguimiento de la propia OIM."
    ),
    "INFORM Risk": (
        "Iniciativa interinstitucional coordinada por el **Programa de "
        "las Naciones Unidas para el Desarrollo (PNUD)**, con dirección "
        "científica del **Centro Común de Investigación (JRC) de la "
        "Comisión Europea**, institución de la **Unión Europea**."
    ),
    "OPS / OMS": (
        "La **OPS** es el organismo especializado en salud del sistema "
        "interamericano y la **Oficina Regional para las Américas de "
        "la OMS**; la **OMS** es una agencia especializada de Naciones Unidas."
    ),
    "OPHI / IPM (MPI)": (
        "Centro académico de investigación perteneciente a la "
        "**Universidad de Oxford (Reino Unido)**."
    ),
    "IPC": (
        "Alianza internacional de organismos de Naciones Unidas, "
        "organizaciones humanitarias y entidades técnicas. Su unidad "
        "mundial de apoyo está alojada en la **Organización de las "
        "Naciones Unidas para la Alimentación y la Agricultura (FAO)**; "
        "también participa el **JRC de la Comisión Europea**."
    ),
    "OCHA / PiN": (
        "La **Oficina de Coordinación de Asuntos Humanitarios (OCHA)** "
        "pertenece a Naciones Unidas; **PiN** es un indicador utilizado "
        "en los procesos de planificación humanitaria, no otra organización."
    ),
    "OCHA / 3W": (
        "Información de coordinación humanitaria de la **Oficina de "
        "Coordinación de Asuntos Humanitarios de las Naciones Unidas "
        "(OCHA)**; **3W** es un formato de registro de presencia operativa."
    ),
    "ReliefWeb": (
        "Servicio de información humanitaria gestionado por **OCHA**, "
        "oficina de las **Naciones Unidas**."
    ),
    "HDX / HAPI": (
        "Plataforma de datos y servicio de consulta gestionados en el "
        "marco de **OCHA / Centro para Datos Humanitarios**, de las "
        "**Naciones Unidas**. Distribuyen datos de diversas instituciones."
    ),
}

def guia_fuentes():
    """Referencia legible y consultable en las cuatro secciones del tablero."""
    with st.expander("Fuentes de información: siglas, indicadores y alcance"):
        st.markdown(
            "Consulta el **nombre completo, la vinculación institucional "
            "y los indicadores** de cada fuente utilizada por el Observatorio. "
            "Se distingue entre organismos de Naciones Unidas, entidades "
            "de la Unión Europea, universidades, organizaciones "
            "independientes y plataformas de intercambio de datos."
        )
        tabs = st.tabs(list(FUENTES))
        for tab, (_, items) in zip(tabs, FUENTES.items()):
            with tab:
                for idx, (sigla, expansion, contenido, enlace) in enumerate(items):
                    st.markdown(
                        f"**{sigla}** — {expansion}\n\n"
                        f"**Vinculación institucional:** "
                        f"{VINCULACIONES[sigla]}\n\n"
                        f"**Información disponible:** {contenido}  \n"
                        f"[Consultar fuente]({enlace})"
                    )
                    if idx < len(items) - 1:
                        st.divider()
