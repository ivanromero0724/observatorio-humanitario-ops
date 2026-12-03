#!/usr/bin/env python3
"""Pruebas de interacciones de cuatro secciones operativas del Observatorio."""
from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]
APP=ROOT/"app.py"
PAGES=[
    "Panorama general", "Amenazas y eventos",
    "Vulnerabilidad y respuesta", "Perfiles por país",
]


def check(at, where):
    assert not at.exception, f"{where}: {[e.message for e in at.exception]}"


def segmented(at, key):
    return [x for x in at.get("segmented_control") if x.key==key]


def sel(at, key):
    return [x for x in at.selectbox if x.key==key]


def main():
    at=AppTest.from_file(str(APP),default_timeout=90)
    at.run()
    check(at,"inicio")
    assert [x.value for x in at.sidebar.radio]==["Panorama general"]

    for page in PAGES:
        at.sidebar.radio[0].set_value(page).run()
        check(at,page)
        if page=="Panorama general":
            assert len(at.get("plotly_chart"))>=5, "Faltan mapas del panorama"
        elif page=="Amenazas y eventos":
            events=sel(at,"op_event_kind")
            if events:
                events[0].set_value("civilian_targeting").run()
                check(at,"evento civil")
            sliders=[x for x in at.get("select_slider") if x.key=="op_event_months"]
            if sliders:
                for months in (1,3,6,9,12):
                    sliders[0].set_value(months).run()
                    check(at,f"eventos {months} meses")
                    sliders=[x for x in at.get("select_slider")
                             if x.key=="op_event_months"]
            groups=segmented(at,"op_amenazas_grupo")
            if groups:
                groups[0].set_value("Delitos y economías ilícitas").run()
                check(at,"delitos UNODC")
                themes=segmented(at,"op_unodc_topic")
                assert themes, "Falta selector de tres temas UNODC"
                for topic,key in [
                    ("Delitos sexuales","unodc_cts"),
                    ("Trata de personas","unodc_glotip"),
                    ("Incautaciones de drogas","unodc_seizures"),
                ]:
                    themes[0].set_value(topic).run()
                    check(at,topic)
                    assert sel(at,"op_unodc_indicator_"+key), (
                        f"No está el selector de la fuente {key}")
                    themes=segmented(at,"op_unodc_topic")
                groups=segmented(at,"op_amenazas_grupo")
                groups[0].set_value("Movilidad y desplazamiento").run()
                check(at,"amenazas · movilidad")
                mob=segmented(at,"op_movilidad_grupo")
                assert mob,"Falta selector Refugio/Desplazamiento"
                mob[0].set_value("Desplazamiento interno").run()
                check(at,"amenazas · desplazamiento")
                assert segmented(at,"op_desplazamiento_modo")
        elif page=="Vulnerabilidad y respuesta":
            groups=segmented(at,"op_vulnerabilidad_grupo")
            if groups:
                groups[0].set_value("Capacidad de respuesta en salud").run()
                check(at,"capacidad sanitaria")
                health=sel(at,"op_health_ind")
                assert health, "Falta selector de capacidad sanitaria"
                health_labels=[str(o) for o in health[0].options]
                assert any("Médicos" in name for name in health_labels), health_labels
                assert not any("Gini" in name for name in health_labels), health_labels
                groups=segmented(at,"op_vulnerabilidad_grupo")
                groups[0].set_value("Determinantes sociales").run()
                check(at,"determinantes sociales")
                social=sel(at,"op_social_ind")
                assert social,"Falta selector de determinantes"
                social_labels=[str(o) for o in social[0].options]
                assert any("Gini" in name or name=="GINI"
                           for name in social_labels), social_labels
                assert any("pobreza multidimensional" in name.lower()
                           or name=="MPI_HEADCOUNT_RATIO"
                           for name in social_labels), social_labels
                assert not any("Médicos" in name for name in social_labels)
                poverty_option=next(o for o in social[0].options
                    if "pobreza multidimensional" in str(o).lower()
                    or o=="MPI_HEADCOUNT_RATIO")
                social[0].set_value(poverty_option).run()
                check(at,"pobreza multidimensional")
                common=[x for x in at.checkbox if x.key=="op_social_common"]
                if common:
                    common[0].set_value(True).run()
                    check(at,"pobreza año común")
                    assert sel(at,"op_social_year")
                groups=segmented(at,"op_vulnerabilidad_grupo")
                groups[0].set_value("Respuesta").run()
                check(at,"respuesta sin FTS")
        else:
            chosen=sel(at,"op_profile_country")
            assert chosen, "Falta selector del perfil"
    print("OK: cuatro secciones y selección temática ACLED/UNODC, salud y sociedad")


if __name__=="__main__":
    main()
