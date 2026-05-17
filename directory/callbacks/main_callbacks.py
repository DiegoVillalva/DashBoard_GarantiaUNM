"""
directory/callbacks/main_callbacks.py
Todos los callbacks de Dash centralizados aquí.
Los callbacks NO procesan datos directamente — delegan a processor.py.
"""

from dash import Input, Output, State, callback, no_update
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))

from directory.data.processor import (
    apply_filters, calc_kpis, resumen_por_ejecutivo,
    get_dias, get_meses
)
from directory.components.layout_components import (
    build_kpi_row, build_exec_grid
)


def register_callbacks(app, df_original, ejec_map):
    """
    Registra todos los callbacks de la app.
    df_original: DataFrame completo (enriquecido) leído al inicio.
    ejec_map: dict de ejecutivos desde JSON.
    """

    # ── 1. Botones de plaza → actualizar store y clases ───────────────────────
    @app.callback(
        Output("store-plaza", "data"),
        Output("btn-todos", "className"),
        Output("btn-gye",   "className"),
        Output("btn-uio",   "className"),
        Input("btn-todos",  "n_clicks"),
        Input("btn-gye",    "n_clicks"),
        Input("btn-uio",    "n_clicks"),
        prevent_initial_call=False,
    )
    def update_plaza(n_todos, n_gye, n_uio):
        from dash import ctx
        triggered = ctx.triggered_id if ctx.triggered_id else "btn-todos"

        base  = "plaza-btn"
        clases = {
            "btn-todos": base,
            "btn-gye":   base,
            "btn-uio":   base,
        }

        if triggered == "btn-gye":
            clases["btn-gye"] = f"{base} active-gye"
            plaza = "GUAYAQUIL"
        elif triggered == "btn-uio":
            clases["btn-uio"] = f"{base} active-uio"
            plaza = "QUITO"
        else:
            clases["btn-todos"] = f"{base} active-todos"
            plaza = "TODOS"

        return plaza, clases["btn-todos"], clases["btn-gye"], clases["btn-uio"]


    # ── 2. Filtro de día depende de año+mes seleccionados ─────────────────────
    @app.callback(
        Output("filter-dia", "options"),
        Output("filter-dia", "value"),
        Input("filter-año", "value"),
        Input("filter-mes", "value"),
    )
    def update_dias(anio, mes):
        anio_val = None if anio == "TODOS" else anio
        mes_val  = None if mes  == "TODOS" else mes
        dias = get_dias(df_original, anio=anio_val, mes=mes_val)
        opciones = [{"label": "Todos los días", "value": "TODOS"}] + \
                   [{"label": str(d), "value": d} for d in dias]
        return opciones, "TODOS"


    # ── 3. Callback principal: filtros → KPIs + tarjetas ejecutivos ───────────
    @app.callback(
        Output("kpi-container",  "children"),
        Output("exec-container", "children"),
        Input("filter-año",      "value"),
        Input("filter-mes",      "value"),
        Input("filter-dia",      "value"),
        Input("filter-busqueda", "value"),
        Input("store-plaza",     "data"),
    )
    def update_dashboard(anio, mes, dia, busqueda, plaza):
        anio_val  = None if anio     == "TODOS" else anio
        mes_val   = None if mes      == "TODOS" else mes
        dia_val   = None if dia      == "TODOS" else dia
        plaza_val = None if plaza    == "TODOS" else plaza

        df = apply_filters(
            df_original.copy(),
            anio=anio_val,
            mes=mes_val,
            dia=dia_val,
            plaza=plaza_val,
            busqueda=busqueda,
        )

        kpis    = calc_kpis(df)
        resumen = resumen_por_ejecutivo(df, ejec_map)

        return build_kpi_row(kpis), build_exec_grid(resumen)
