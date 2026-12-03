"""Observatorio OPS/OMS · organización funcional definida por Laura.

Cuatro vistas: panorama, amenazas (incluye movilidad y UNODC),
vulnerabilidad/respuesta y fichas nacionales. Semáforo descriptivo, no riesgo OPS.
"""
from __future__ import annotations
import streamlit as st

from observatorio_v2 import load_all
from observatorio_v5 import quality_footer
from estilo_coe import STYLE, header
from paginas_operativas import amenazas_page, vulnerabilidad_page, perfil_page
from panorama_general import panorama_page

PAGES=[
    "Panorama general",
    "Amenazas y eventos",
    "Vulnerabilidad y respuesta",
    "Perfiles por país",
]


def main():
    st.set_page_config(page_title="Observatorio Humanitario · OPS/OMS",
       page_icon="🌎",layout="wide",initial_sidebar_state="expanded")
    st.markdown(STYLE,unsafe_allow_html=True)
    D=load_all()
    countries=D["countries"]
    if countries.empty:
        st.error("El catálogo de países está vacío o no disponible.")
        st.stop()
    names=countries.set_index("iso3")["pais"].to_dict()
    with st.sidebar:
        st.markdown("### OPS / OMS")
        st.caption("Programa de Emergencias en Salud · PHE")
        page=st.radio("Secciones del Observatorio",PAGES,key="nav")
        st.divider()
        region=st.selectbox("Subregión",
            ["Todas las Américas"]+
            sorted(countries["subregion"].dropna().unique()),key="region")
        regional=(countries if region=="Todas las Américas" else
             countries[countries["subregion"]==region])
        opts=sorted(regional["iso3"],key=lambda code:names.get(code,code))
        scope=st.selectbox("Ámbito",["Todos los países"]+opts,
               format_func=lambda code:names.get(code,code),key="scope")
        selected=set(opts) if scope=="Todos los países" else {scope}
    header()
    with st.expander("Cómo interpretar los datos y las fuentes del Observatorio"):
        st.markdown(
            "El Observatorio reúne fuentes con periodos, coberturas y unidades "
            "**diferentes**. Los datos no constituyen un índice único ni una "
            "clasificación institucional de riesgo. "
            "**Eventos** (ACLED e IDMC IDU) no equivalen a personas afectadas; "
            "las **muertes ACLED** son estimaciones asociadas a eventos; "
            "las **víctimas de trata detectadas** representan registros de "
            "autoridades, no todas las víctimas; y las **incautaciones** miden "
            "kilogramos por sustancia, no prevalencia de consumo. "
            "Las tasas UNODC CTS corresponden a delitos registrados por "
            "100.000 habitantes, no a una encuesta de victimización."
        )
        st.caption(
            "Los cortes se identifican en cada visualización; una ausencia de "
            "registros no equivale a cero. Los semáforos del panorama son "
            "terciles relativos de los recuentos disponibles por indicador y mes, "
            "sin umbrales oficiales de alerta. Fuentes: OCHA HAPI/ACLED, IDMC, "
            "UNODC CTS/GLOTIP/incautaciones, OPS, INFORM, ACAPS, ACNUR y OIM."
        )
    if page==PAGES[0]:
        panorama_page(D,selected,names)
    elif page==PAGES[1]:
        amenazas_page(D,selected,names)
    elif page==PAGES[2]:
        vulnerabilidad_page(D,selected,names)
    else:
        perfil_page(D,selected,names)
    quality_footer(D,selected)
    st.caption("Fuentes: OCHA HAPI/ACLED, IDMC, UNODC CTS/GLOTIP/"
      "incautaciones, ACAPS, ACNUR, OIM DTM, AWSD, INFORM, OPS y ReliefWeb. "
      "Indicadores con fechas y cobertura distintas; no implica una alerta "
      "institucional ni sustituye la validación técnica.")

if __name__=="__main__":
    main()
