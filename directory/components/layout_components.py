"""
directory/components/layout_components.py
Funciones puras que devuelven componentes Dash (html.Div, dcc.*, etc.)
Sin lógica de negocio — solo construcción visual.
"""

from dash import html, dcc
import config as cfg


# ══════════════════════════════════════════════════════════════════════════════
# TOPBAR
# ══════════════════════════════════════════════════════════════════════════════

def build_topbar(total_registros: int = 0) -> html.Div:
    return html.Div(className="topbar", children=[
        html.Div(className="topbar-brand", children=[
            html.Div("G", className="topbar-icon"),
            html.Div([
                html.Div("Dashboard Garantías", className="topbar-title"),
                html.Div("Análisis por Ejecutivo · v1.0", className="topbar-subtitle"),
            ])
        ]),
        html.Div(className="topbar-meta", children=[
            html.Span(f"📊 {total_registros:,} registros cargados", className="badge-total"),
        ])
    ])


# ══════════════════════════════════════════════════════════════════════════════
# FILTROS
# ══════════════════════════════════════════════════════════════════════════════

def build_filters(años: list, meses: list) -> html.Div:
    """Panel de filtros con dropdowns y búsqueda."""

    opciones_año = [{"label": str(a), "value": a} for a in años]
    opciones_mes = meses  # Ya vienen formateados desde processor

    return html.Div(className="filters-panel", children=[

        # Año
        html.Div(className="filter-group", children=[
            html.Label("Año", className="filter-label"),
            dcc.Dropdown(
                id="filter-año",
                options=[{"label": "Todos los años", "value": "TODOS"}] + opciones_año,
                value="TODOS",
                clearable=False,
            )
        ]),

        # Mes
        html.Div(className="filter-group", children=[
            html.Label("Mes", className="filter-label"),
            dcc.Dropdown(
                id="filter-mes",
                options=[{"label": "Todos los meses", "value": "TODOS"}] + opciones_mes,
                value="TODOS",
                clearable=False,
            )
        ]),

        # Día
        html.Div(className="filter-group", children=[
            html.Label("Día", className="filter-label"),
            dcc.Dropdown(
                id="filter-dia",
                options=[{"label": "Todos los días", "value": "TODOS"}],
                value="TODOS",
                clearable=False,
            )
        ]),

        # Búsqueda
        html.Div(className="filter-group", style={"flex": "2", "minWidth": "220px"}, children=[
            html.Label("Búsqueda", className="filter-label"),
            dcc.Input(
                id="filter-busqueda",
                type="text",
                placeholder="Buscar ejecutivo, negocio o chasis…",
                className="search-input",
                debounce=True,
            )
        ]),

        # Botones Plaza
        html.Div(className="filter-group", style={"minWidth": "240px"}, children=[
            html.Label("Plaza", className="filter-label"),
            html.Div(className="plaza-btn-group", children=[
                html.Button("Todos",     id="btn-todos", n_clicks=0,
                            className="plaza-btn active-todos"),
                html.Button("Guayaquil", id="btn-gye",   n_clicks=0,
                            className="plaza-btn"),
                html.Button("Quito",     id="btn-uio",   n_clicks=0,
                            className="plaza-btn"),
            ])
        ]),

        # Store para plaza activa
        dcc.Store(id="store-plaza", data="TODOS"),
    ])


# ══════════════════════════════════════════════════════════════════════════════
# KPI CARDS
# ══════════════════════════════════════════════════════════════════════════════

def build_kpi_card(label: str, value, icon: str, sub: str = "", color: str = "") -> html.Div:
    color_class = f"kpi-value {color}" if color else "kpi-value"
    return html.Div(className="kpi-card", children=[
        html.Div(icon, className="kpi-icon"),
        html.Div(label, className="kpi-label"),
        html.Div(f"{value:,}" if isinstance(value, int) else str(value),
                 className=color_class),
        html.Div(sub, className="kpi-sub") if sub else None,
    ])


def build_kpi_row(kpis: dict) -> html.Div:
    return html.Div(className="kpi-row", id="kpi-row", children=[
        build_kpi_card("Total transacciones",       kpis["transacciones"], "🔄", color=""),
        build_kpi_card("Adhesiones generadas",      kpis["adhesiones"],    "📋", color="teal"),
        build_kpi_card("Diligencias generadas",     kpis["diligencias"],   "📁", color="blue"),
        build_kpi_card("Restituciones",             kpis["restituciones"], "🔁", color=""),
    ])


# ══════════════════════════════════════════════════════════════════════════════
# TARJETA EJECUTIVO
# ══════════════════════════════════════════════════════════════════════════════

def build_exec_card(data: dict) -> html.Div:
    """Construye la tarjeta visual de un ejecutivo."""
    nombre   = data["nombre"]
    plaza    = data["plaza"]
    adh      = data["adhesiones"]
    rest     = data["restituciones"]
    dilig    = data["diligencias"]

    # Iniciales para avatar
    partes   = nombre.replace(".", "").split()
    iniciales = "".join(p[0] for p in partes[:2]).upper()

    plaza_class = "exec-plaza-badge badge-gye" if plaza == "GUAYAQUIL" else "exec-plaza-badge badge-uio"
    plaza_label = "GYE" if plaza == "GUAYAQUIL" else "UIO"

    return html.Div(className="exec-card", children=[
        html.Div(className="exec-card-header", children=[
            html.Div(iniciales, className="exec-avatar"),
            html.Div([
                html.Div(nombre, className="exec-name"),
                html.Span(plaza_label, className=plaza_class),
            ])
        ]),
        html.Div(className="exec-metrics", children=[
            html.Div(className="exec-metric", children=[
                html.Div(f"{adh:,}",  className="exec-metric-val teal"),
                html.Div("Adhesiones", className="exec-metric-lbl"),
            ]),
            html.Div(className="exec-metric", children=[
                html.Div(f"{rest:,}", className="exec-metric-val orange"),
                html.Div("Restit.", className="exec-metric-lbl"),
            ]),
            html.Div(className="exec-metric", children=[
                html.Div(f"{dilig:,}", className="exec-metric-val blue"),
                html.Div("Diligenc.", className="exec-metric-lbl"),
            ]),
        ])
    ])


def build_exec_grid(resumen: list) -> html.Div:
    """Grid de tarjetas de ejecutivos. Muestra empty state si no hay datos."""
    if not resumen:
        return html.Div(className="empty-state", children=[
            html.Div("🔍", className="empty-state-icon"),
            html.Div("Sin resultados", className="empty-state-text"),
            html.Div("Ajusta los filtros para ver datos de ejecutivos.",
                     className="empty-state-sub"),
        ])

    return html.Div(
        className="exec-grid",
        id="exec-grid",
        children=[build_exec_card(d) for d in resumen]
    )
