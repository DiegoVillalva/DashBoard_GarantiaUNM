"""
directory/data/connector.py
Capa de abstracción para la fuente de datos.
Swapping DATA_SOURCE en config.py migra automáticamente a Oracle.
"""

import json
import pandas as pd
from pathlib import Path

# Importación relativa-segura desde cualquier CWD
import sys
sys.path.insert(0, str(Path(__file__).parents[2]))
import config as cfg


# ══════════════════════════════════════════════════════════════════════════════
# LECTOR EXCEL
# ══════════════════════════════════════════════════════════════════════════════

def _load_excel() -> pd.DataFrame:
    """Lee la hoja de Excel y normaliza tipos."""
    df = pd.read_excel(
        cfg.EXCEL_PATH,
        sheet_name=cfg.EXCEL_SHEET,
        dtype=str,          # Leer todo como str primero para evitar casteos sucios
    )
    df.columns = df.columns.str.strip().str.upper()

    # Convertir columnas de fecha
    for col in [cfg.COL_FECHA_ADH, cfg.COL_FECHA_DILIG, cfg.COL_FECHA_ING]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")

    return df


# ══════════════════════════════════════════════════════════════════════════════
# LECTOR ORACLE (esqueleto — activar al migrar)
# ══════════════════════════════════════════════════════════════════════════════

def _load_oracle() -> pd.DataFrame:
    """
    Lee datos desde Oracle DB.
    Requiere: pip install cx_Oracle sqlalchemy
    Descomentar y completar DSN / credenciales en config.py
    """
    # import cx_Oracle
    # from sqlalchemy import create_engine
    # engine = create_engine(
    #     f"oracle+cx_oracle://{cfg.ORACLE_USER}:{cfg.ORACLE_PASSWORD}@{cfg.ORACLE_DSN}"
    # )
    # query = f"SELECT * FROM {cfg.ORACLE_TABLE}"
    # df = pd.read_sql(query, engine)
    # df.columns = df.columns.str.upper()
    # for col in [cfg.COL_FECHA_ADH, cfg.COL_FECHA_DILIG, cfg.COL_FECHA_ING]:
    #     if col in df.columns:
    #         df[col] = pd.to_datetime(df[col], errors="coerce")
    # return df
    raise NotImplementedError("Configura Oracle en config.py antes de usar este modo.")


# ══════════════════════════════════════════════════════════════════════════════
# PUNTO DE ENTRADA ÚNICO
# ══════════════════════════════════════════════════════════════════════════════

def get_data() -> pd.DataFrame:
    """Devuelve el DataFrame según DATA_SOURCE definido en config.py."""
    if cfg.DATA_SOURCE == "excel":
        return _load_excel()
    elif cfg.DATA_SOURCE == "oracle":
        return _load_oracle()
    else:
        raise ValueError(f"DATA_SOURCE inválido: {cfg.DATA_SOURCE}")


def get_ejecutivos_map() -> dict:
    """Carga el JSON de ejecutivos → plazas."""
    with open(cfg.EJECUTIVOS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    return data["ejecutivos"]


def get_plazas() -> list:
    """Lista de plazas disponibles."""
    with open(cfg.EJECUTIVOS_JSON, encoding="utf-8") as f:
        data = json.load(f)
    return data["plazas"]
