"""
config.py — Configuración central del proyecto DashboardUnm
Modifica aquí para migrar de Excel a Oracle sin tocar el resto del código.
"""

import os
from pathlib import Path

# ─── Rutas base ────────────────────────────────────────────────────────────────
BASE_DIR  = Path(__file__).parent
DATA_DIR  = BASE_DIR / "directory"
ASSET_DIR = BASE_DIR / "directory" / "assets"

# ─── Fuente de datos ───────────────────────────────────────────────────────────
DATA_SOURCE = "excel"          # Opciones: "excel" | "oracle"

# Excel
EXCEL_PATH      = BASE_DIR / "AdhesionesGarantia.xlsx"
EXCEL_SHEET     = "Adhesiones"

# Oracle (descomentar y rellenar al migrar)
# ORACLE_USER     = os.getenv("ORA_USER", "")
# ORACLE_PASSWORD = os.getenv("ORA_PASS", "")
# ORACLE_DSN      = os.getenv("ORA_DSN",  "localhost:1521/ORCL")
# ORACLE_TABLE    = "ADHESIONES_GARANTIA"

# ─── JSON ejecutivos / plazas ──────────────────────────────────────────────────
EJECUTIVOS_JSON = DATA_DIR / "ejecutivos_plazas.json"

# ─── Columnas del dataset ──────────────────────────────────────────────────────
COL_EJECUTIVO   = "RESPONSABLE_ADH"
COL_NEGOCIO     = "NOM_NEGOCIO"
COL_FECHA_ADH   = "FEC_ASIENTOADHES"
COL_FECHA_DILIG = "F_ARF_G_ORIGINARSA"
COL_PLAZA       = "PLAZA_REQUERIMIENTO"
COL_CONCESION   = "CONCESIONARIO"
COL_TRACKING    = "TRACKING_ACTUAL"
COL_ESTADO      = "IND_ESTADO"
COL_SLA         = "CUMPLIMIENTO_SLA"
COL_CHASIS      = "CHASIS"
COL_FECHA_ING   = "FECHA_INGRESO"

# Valor que identifica una "restitución" dentro de IND_ESTADO
ESTADO_RESTITUCION = "RESTITUIDO"

# ─── Diseño / UI ───────────────────────────────────────────────────────────────
APP_TITLE = "Dashboard Garantías — Análisis por Ejecutivo"

COLORS = {
    "navy":    "#031F40",
    "blue":    "#001D86",
    "teal":    "#2FE0A1",
    "mid":     "#11479C",
    "white":   "#FFFFFF",
    "light":   "#F0F4FA",
    "muted":   "#8A9BB5",
    "card_bg": "#061E3A",
}
