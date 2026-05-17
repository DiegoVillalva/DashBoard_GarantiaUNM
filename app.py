"""
Ejecutar: python app.py
Abrir: http://127.0.0.1:8050
"""

import sys
from pathlib import Path

# Garantizar imports relativos correctos desde cualquier CWD
sys.path.insert(0, str(Path(__file__).parent))

import dash
from dash import html, dcc

import config as cfg
from directory.data.connector  import get_data, get_ejecutivos_map
from directory.data.processor  import enrich, calc_kpis, resumen_por_ejecutivo, get_años, get_meses
from directory.components.layout_components import (
    build_topbar, build_filters, build_kpi_row, build_exec_grid
)
from directory.callbacks.main_callbacks import register_callbacks


# ══════════════════════════════════════════════════════════════════════════════
# 1. CARGA Y ENRIQUECIMIENTO INICIAL (una sola vez al arrancar)
# ══════════════════════════════════════════════════════════════════════════════

print("📂 Cargando datos…")
ejec_map   = get_ejecutivos_map()
df_raw     = get_data()
df         = enrich(df_raw, ejec_map)
print(f"✅ {len(df):,} registros cargados desde '{cfg.DATA_SOURCE.upper()}'")

# KPIs y resumen iniciales (sin filtros)
kpis_init    = calc_kpis(df)
resumen_init = resumen_por_ejecutivo(df, ejec_map)
años         = get_años(df)
meses        = get_meses(df)


# ══════════════════════════════════════════════════════════════════════════════
# 2. INICIALIZACIÓN DE DASH
# ══════════════════════════════════════════════════════════════════════════════

app = dash.Dash(
    __name__,
    title=cfg.APP_TITLE,
    assets_folder=str(cfg.ASSET_DIR),   # Apunta a directory/assets/
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"},
        {"charset": "UTF-8"},
    ]
)
server = app.server   # Exponer Flask server para despliegue (gunicorn, etc.)


# ══════════════════════════════════════════════════════════════════════════════
# 3. LAYOUT
# ══════════════════════════════════════════════════════════════════════════════

app.layout = html.Div([

    # Top bar
    build_topbar(total_registros=len(df)),

    # Contenido principal
    html.Div(className="main-content", children=[

        # Header de sección
        html.Div(className="section-header", children=[
            html.H2("Análisis por Ejecutivo", className="section-title"),
            html.P(
                "Vista alimentada por Base de Adhesiones y Garantías. "
                "Muestra volumen combinado de adhesiones, restituciones y diligencias por ejecutivo.",
                className="section-desc"
            ),
        ]),

        # Panel de filtros
        build_filters(años=años, meses=meses),

        # KPIs (contenedor dinámico)
        html.Div(id="kpi-container", children=build_kpi_row(kpis_init)),

        # Resumen ejecutivos
        html.Div(className="section-header", style={"marginTop": "28px"}, children=[
            html.H3("Resumen por Ejecutivo", className="section-title",
                    style={"fontSize": "16px"}),
        ]),

        # Grid de tarjetas ejecutivos (contenedor dinámico)
        html.Div(id="exec-container", children=build_exec_grid(resumen_init)),

    ]),

])


# ══════════════════════════════════════════════════════════════════════════════
# 4. CALLBACKS
# ══════════════════════════════════════════════════════════════════════════════

register_callbacks(app, df, ejec_map)


# ══════════════════════════════════════════════════════════════════════════════
# 5. SERVIDOR
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app.run(
        debug=False,
        host="0.0.0.0",
        port=8050,
    )
