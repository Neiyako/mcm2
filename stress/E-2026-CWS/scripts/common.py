"""Shared helpers for the E-2026-CWS stress test (region cloud-water framing)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROJECT = Path(__file__).resolve().parents[3]
if str(PROJECT / "src") not in sys.path:
    sys.path.insert(0, str(PROJECT / "src"))

DATA = ROOT / "data"
OUT = ROOT / "outputs"
FIG = ROOT / "figures"
VAL = ROOT / "validation"
PAPER = ROOT / "paper"

R_EARTH = 6.371e6
R_D = 287.05
G = 9.80665
RHO_W = 1000.0
N_LEVEL, N_LAT, N_LON = 4, 3, 3
FEATURES = ["air_temp_K", "specific_humidity_kgkg", "rel_humidity_pct",
            "u_wind_ms", "v_wind_ms", "omega_Pas"]
FEATURES_PLUS_P = FEATURES + ["pressure_hpa"]
TARGET = "cloud_water_index_kgkg"
TARGET_ICE = "ice_water_index_kgkg"
KEY_TIME = "datetime_utc"

RH_BINS = [0, 30, 45, 60, 75, 100, 150]
RH_LABELS = ["[0,30)", "[30,45)", "[45,60)", "[60,75)", "[75,100)", "[100,150)"]


def save_json(obj: Any, path: str | Path) -> Path:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2, default=_default), encoding="utf-8")
    return p


def _default(o: Any):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.ndarray,)):
        return o.tolist()
    return str(o)


def load_all() -> dict[str, pd.DataFrame]:
    return {
        "real": pd.read_csv(DATA / "observations_2019-2022.csv"),
        "hold": pd.read_csv(DATA / "observations_2023.csv"),
        "sim": pd.read_csv(DATA / "simulation_2015-2018.csv"),
    }


def constants() -> dict[str, str]:
    df = pd.read_csv(DATA / "region_and_constants.csv")
    return dict(zip(df["key"], df["value"]))


def fill_mask(df: pd.DataFrame) -> pd.Series:
    """Zero-fill missing pattern: q==0 and rh==0 while T is physical."""
    return ((df["specific_humidity_kgkg"] == 0) & (df["rel_humidity_pct"] == 0)
            & (df["air_temp_K"] > 180) & (df["air_temp_K"] < 340))


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Drop zero-fill rows (model training/statistics)."""
    return df.loc[~fill_mask(df)].reset_index(drop=True)


def cube(df: pd.DataFrame, col: str) -> np.ndarray:
    """Reshape a canonical time-major table to (nt, 4, 3, 3)."""
    nt = df[KEY_TIME].nunique()
    vals = df[col].to_numpy(dtype=float)
    if vals.size != nt * N_LEVEL * N_LAT * N_LON:
        raise ValueError(f"{col}: size {vals.size} != {nt}*4*3*3; table must be complete grid")
    return vals.reshape(nt, N_LEVEL, N_LAT, N_LON)


def layer_weights(df: pd.DataFrame) -> np.ndarray:
    """Per-cell air mass weight (kg) for the three 100-hPa layers, shape (nt,3,3,3)."""
    T = cube(df, "air_temp_K")
    p = cube(df, "pressure_hpa") * 100.0  # physical Pa for geometry
    lat = cube(df, "lat_deg")
    rho = p / (R_D * T)
    dlam = np.deg2rad(2.5); dphi = np.deg2rad(2.5)
    area = dphi * dlam * R_EARTH ** 2 * np.cos(np.deg2rad(lat))
    dz = np.zeros_like(T)
    for k in range(N_LEVEL - 1):
        tbar = 0.5 * (T[:, k] + T[:, k + 1])
        dz[:, k] = (R_D * tbar / G) * np.log(p[:, k] / p[:, k + 1])
    return rho[:, :3] * area[:, :3] * dz[:, :3]


def resource_total(df: pd.DataFrame, w: np.ndarray | None = None, target: str = TARGET) -> np.ndarray:
    """W(t) in m^3 per 6-hour step for every time step."""
    if w is None:
        w = layer_weights(df)
    qc = cube(df, target)[:, :3]
    return (w * qc).sum(axis=(1, 2, 3)) / RHO_W


def subset_total(df: pd.DataFrame, drop_cells: list[tuple[int, int]] | None = None,
                 drop_levels: list[int] | None = None, target: str = TARGET) -> np.ndarray:
    """Sparse-network total estimator: area-weighted mean of observed cells applied to region."""
    w = layer_weights(df)
    qc = cube(df, target)[:, :3]
    wm = w.copy()
    mask = np.ones((3, N_LAT, N_LON), dtype=bool)
    if drop_cells:
        for j, i in drop_cells:
            mask[:, j, i] = False
    if drop_levels:
        for k in drop_levels:
            if k < 3:
                mask[k] = False
    full = w.sum(axis=(1, 2, 3))
    wm = wm * mask[None, :, :, :]
    num = (wm * qc).sum(axis=(1, 2, 3))
    den = wm.sum(axis=(1, 2, 3))
    return (num / np.maximum(den, 1e-30) * full) / RHO_W


def target_mu(df: pd.DataFrame, *, calibrated: bool = False) -> np.ndarray:
    """Theoretical conditional mean mu(X)=kappa*C*q_s using the problem's p=1e4*L convention.

    ``calibrated=True`` multiplies by exp(-sigma^2/2), matching the provided
    ceiling constant convention (which uses z=0 substituted into Y).
    """
    T = df["air_temp_K"].to_numpy(float)
    rh = df["rel_humidity_pct"].to_numpy(float)
    L = df["pressure_hpa"].to_numpy(float)
    p = 1e4 * L  # documented non-physical convention in target_definition.md
    tc = T - 273.15
    es = 611.2 * np.exp(17.67 * tc / (tc + 243.5))
    qs = 0.622 * es / np.maximum(p - 0.378 * es, 1e-6)
    C = np.clip((rh - 55.0) / (100.0 - 55.0), 0.0, 1.0)
    mu = 0.0012 * C * qs
    if calibrated:
        mu = mu * np.exp(-0.55 ** 2 / 2)
    return mu


def ceiling_r2(df: pd.DataFrame, *, calibrated: bool = False) -> float:
    y = df[TARGET].to_numpy(float)
    mu = target_mu(df, calibrated=calibrated)
    return float(1.0 - np.var(y - mu) / np.var(y))


def add_time_index(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["_time"] = pd.to_datetime(df[KEY_TIME])
    return df


def step_ids(df: pd.DataFrame) -> np.ndarray:
    """Integer time-step id (0..nt-1) per row; requires canonical order."""
    times = pd.to_datetime(df[KEY_TIME])
    uniq = pd.Index(pd.unique(times))
    return uniq.get_indexer(times)


def save_csv(df: pd.DataFrame, path: str | Path) -> Path:
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, index=False)
    return p
