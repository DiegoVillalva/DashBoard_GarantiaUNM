"""
directory/data/processor.py
Toda la lógica de negocio y transformaciones sobre el DataFrame.
Los callbacks solo llaman funciones de este módulo — nunca manipulan datos crudos.
"""

import pandas as pd
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[2]))
import config as cfg


# ══════════════════════════════════════════════════════════════════════════════
# ENRIQUECIMIENTO INICIAL
# ══════════════════════════════════════════════════════════════════════════════

def enrich(df: pd.DataFrame, ejec_map: dict) -> pd.DataFrame:
    """
    Añade columnas derivadas al DataFrame principal:
    - AÑO, MES, DIA extraídos de FEC_ASIENTOADHES
    - PLAZA_EJECUTIVO desde el JSON (respaldo de PLAZA_REQUERIMIENTO)
    - FLAG_RESTITUCION booleano
    - FLAG_DILIGENCIA booleano
    """
    if cfg.COL_FECHA_ADH in df.columns:
        df["AÑO"]  = df[cfg.COL_FECHA_ADH].dt.year.astype("Int64")
        df["MES"]  = df[cfg.COL_FECHA_ADH].dt.month.astype("Int64")
        df["DIA"]  = df[cfg.COL_FECHA_ADH].dt.day.astype("Int64")
        df["MES_NOMBRE"] = df[cfg.COL_FECHA_ADH].dt.strftime("%B")

    # Mapa ejecutivo → plaza desde JSON (fuente de verdad)
    plaza_map = {k: v["plaza"] for k, v in ejec_map.items()}
    if cfg.COL_EJECUTIVO in df.columns:
        df["PLAZA_EJECUTIVO"] = (
            df[cfg.COL_EJECUTIVO].str.strip().str.upper().map(plaza_map)
        )

    # Flags
    if cfg.COL_ESTADO in df.columns:
        df["FLAG_RESTITUCION"] = (
            df[cfg.COL_ESTADO].str.strip().str.upper() == cfg.ESTADO_RESTITUCION
        )

    if cfg.COL_FECHA_DILIG in df.columns:
        df["FLAG_DILIGENCIA"] = df[cfg.COL_FECHA_DILIG].notna()

    return df


# ══════════════════════════════════════════════════════════════════════════════
# FILTRADO
# ══════════════════════════════════════════════════════════════════════════════

def apply_filters(
    df: pd.DataFrame,
    anio:    Optional[int]  = None,
    mes:     Optional[int]  = None,
    dia:     Optional[int]  = None,
    plaza:   Optional[str]  = None,   # "GUAYAQUIL" | "QUITO" | None = Todos
    busqueda: Optional[str] = None,   # texto libre
) -> pd.DataFrame:
    """Devuelve el DataFrame filtrado según los parámetros recibidos desde los callbacks."""

    if anio and "AÑO" in df.columns:
        df = df[df["AÑO"] == int(anio)]

    if mes and "MES" in df.columns:
        df = df[df["MES"] == int(mes)]

    if dia and "DIA" in df.columns:
        df = df[df["DIA"] == int(dia)]

    if plaza and plaza != "TODOS":
        df = df[df["PLAZA_EJECUTIVO"].str.upper() == plaza.upper()]

    if busqueda and busqueda.strip():
        q = busqueda.strip().upper()
        mask = pd.Series(False, index=df.index)
        for col in [cfg.COL_EJECUTIVO, cfg.COL_NEGOCIO, cfg.COL_CHASIS]:
            if col in df.columns:
                mask |= df[col].str.upper().str.contains(q, na=False)
        df = df[mask]

    return df


# ══════════════════════════════════════════════════════════════════════════════
# KPIs GLOBALES
# ══════════════════════════════════════════════════════════════════════════════

def calc_kpis(df: pd.DataFrame) -> dict:
    """Calcula las 4 tarjetas KPI principales."""
    total_transacciones = len(df)

    total_adhesiones = len(df)  # Cada fila es una adhesión

    total_diligencias = int(df["FLAG_DILIGENCIA"].sum()) if "FLAG_DILIGENCIA" in df.columns else 0

    total_restituciones = int(df["FLAG_RESTITUCION"].sum()) if "FLAG_RESTITUCION" in df.columns else 0

    return {
        "transacciones": total_transacciones,
        "adhesiones":    total_adhesiones,
        "diligencias":   total_diligencias,
        "restituciones": total_restituciones,
    }


# ══════════════════════════════════════════════════════════════════════════════
# RESUMEN POR EJECUTIVO
# ══════════════════════════════════════════════════════════════════════════════

def resumen_por_ejecutivo(df: pd.DataFrame, ejec_map: dict) -> list[dict]:
    """
    Devuelve lista de dicts con métricas individuales por ejecutivo,
    ordenada de mayor a menor adhesiones.
    """
    if cfg.COL_EJECUTIVO not in df.columns:
        return []

    resultados = []
    for codigo, info in ejec_map.items():
        sub = df[df[cfg.COL_EJECUTIVO].str.strip().str.upper() == codigo]
        if sub.empty:
            continue

        adhesiones   = len(sub)
        restituciones = int(sub["FLAG_RESTITUCION"].sum()) if "FLAG_RESTITUCION" in sub.columns else 0
        diligencias   = int(sub["FLAG_DILIGENCIA"].sum())  if "FLAG_DILIGENCIA"  in sub.columns else 0

        resultados.append({
            "codigo":       codigo,
            "nombre":       info.get("nombre_completo", codigo),
            "plaza":        info.get("plaza", "—"),
            "adhesiones":   adhesiones,
            "restituciones": restituciones,
            "diligencias":  diligencias,
        })

    return sorted(resultados, key=lambda x: x["adhesiones"], reverse=True)


# ══════════════════════════════════════════════════════════════════════════════
# HELPERS PARA FILTROS DINÁMICOS
# ══════════════════════════════════════════════════════════════════════════════

def get_años(df: pd.DataFrame) -> list:
    if "AÑO" not in df.columns:
        return []
    return sorted(df["AÑO"].dropna().unique().astype(int).tolist())


def get_meses(df: pd.DataFrame) -> list:
    MESES = {
        1:"Enero", 2:"Febrero", 3:"Marzo", 4:"Abril",
        5:"Mayo", 6:"Junio", 7:"Julio", 8:"Agosto",
        9:"Septiembre", 10:"Octubre", 11:"Noviembre", 12:"Diciembre"
    }
    if "MES" not in df.columns:
        return []
    nums = sorted(df["MES"].dropna().unique().astype(int).tolist())
    return [{"label": MESES.get(m, str(m)), "value": m} for m in nums]


def get_dias(df: pd.DataFrame, anio=None, mes=None) -> list:
    sub = df.copy()
    if anio and "AÑO" in sub.columns:
        sub = sub[sub["AÑO"] == int(anio)]
    if mes and "MES" in sub.columns:
        sub = sub[sub["MES"] == int(mes)]
    if "DIA" not in sub.columns:
        return []
    return sorted(sub["DIA"].dropna().unique().astype(int).tolist())
