"""Core utilities: reproducibility, logging, experiment records, hashing.

All heavy optional dependencies are imported lazily so that the core package
works with a minimal scientific Python environment.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import platform
import random
import subprocess
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


def utc_now() -> str:
    """Return current UTC time in ISO-8601."""
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def set_seed(seed: int = 42) -> None:
    """Fix RNG seeds for Python, NumPy and (when installed) PyTorch."""
    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)
    try:
        import numpy as np

        np.random.seed(seed)
    except Exception:  # pragma: no cover - numpy is a hard dependency in practice
        pass
    try:
        import torch

        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
    except Exception:
        pass


def sha256_file(path: str | Path, chunk: int = 1 << 20) -> str:
    """SHA-256 hex digest of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_commit(repo: str | Path | None = None) -> str:
    """Return current git commit hash or ``'unknown'``."""
    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(repo) if repo else None,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        return out.stdout.strip()
    except Exception:
        return "unknown"


def git_dirty(repo: str | Path | None = None) -> bool:
    try:
        out = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=str(repo) if repo else None,
            capture_output=True,
            text=True,
            timeout=5,
            check=True,
        )
        return bool(out.stdout.strip())
    except Exception:
        return False


def environment_snapshot() -> dict[str, Any]:
    """Record Python, OS, package and git versions for reproducibility."""
    packages = [
        "numpy", "scipy", "pandas", "polars", "sympy", "statsmodels",
        "sklearn", "xgboost", "lightgbm", "catboost", "torch", "optuna",
        "matplotlib", "seaborn", "plotly", "networkx", "geopandas",
        "shap", "cvxpy", "pulp", "ortools", "pyomo",
    ]
    try:
        from importlib.metadata import version

        pkgs = {}
        for p in packages:
            try:
                pkgs[p] = version(p)
            except Exception:
                pkgs[p] = None
    except Exception:  # pragma: no cover
        pkgs = {}
    return {
        "timestamp": utc_now(),
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "git_commit": git_commit(),
        "git_dirty": git_dirty(),
        "packages": pkgs,
        "cwd": os.getcwd(),
    }


def configure_logging(log_file: str | Path | None = None, level: int = logging.INFO) -> logging.Logger:
    """Configure a package logger writing to stderr and optionally a file."""
    logger = logging.getLogger("mcm2")
    logger.setLevel(level)
    logger.handlers.clear()
    fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    sh = logging.StreamHandler(sys.stderr)
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    if log_file:
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        fh = logging.FileHandler(log_file, encoding="utf-8")
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    logger.propagate = False
    return logger


@dataclass
class ExperimentRecord:
    """Metadata for one reproducible experiment run."""

    name: str
    run_id: str
    started_at: str
    finished_at: str | None = None
    seed: int = 42
    config: dict[str, Any] = field(default_factory=dict)
    inputs: list[dict[str, Any]] = field(default_factory=list)
    outputs: list[dict[str, Any]] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)
    verdict: str = "NOT_RUN"
    notes: str = ""
    environment: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def write(self, directory: str | Path) -> Path:
        """Persist ``manifest.json`` into a run directory."""
        d = Path(directory)
        d.mkdir(parents=True, exist_ok=True)
        p = d / "manifest.json"
        p.write_text(json.dumps(self.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        return p


class Experiment:
    """Context manager that records timings, config, inputs, outputs, metrics.

    Example
    -------
    >>> with Experiment("demo", config={"model": "ridge"}, out_dir="runs/demo") as exp:
    ...     exp.record_input("data.csv")
    ...     exp.metrics["r2"] = 0.9
    ...     exp.record_output("result.json")
    """

    def __init__(
        self,
        name: str,
        out_dir: str | Path,
        config: dict[str, Any] | None = None,
        seed: int = 42,
        inputs: Iterable[str | Path] | None = None,
    ) -> None:
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        run_id = datetime.now().strftime("%Y%m%dT%H%M%S") + f"-{os.getpid()}"
        self.record = ExperimentRecord(
            name=name,
            run_id=run_id,
            started_at=utc_now(),
            seed=seed,
            config=dict(config or {}),
            environment=environment_snapshot(),
        )
        self._t0 = time.perf_counter()
        for p in inputs or []:
            self.record_input(p)
        set_seed(seed)
        self.logger = configure_logging(self.out_dir / "run.log")

    def record_input(self, path: str | Path) -> None:
        p = Path(path)
        if p.exists() and p.is_file():
            self.record.inputs.append({
                "path": str(p.resolve()), "bytes": p.stat().st_size, "sha256": sha256_file(p)
            })
        else:
            self.record.inputs.append({"path": str(path), "missing": True})

    def record_output(self, path: str | Path) -> None:
        p = Path(path)
        if p.exists() and p.is_file():
            self.record.outputs.append({
                "path": str(p.resolve()), "bytes": p.stat().st_size, "sha256": sha256_file(p)
            })
        else:
            self.record.outputs.append({"path": str(path), "missing": True})

    def __enter__(self) -> "Experiment":
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.record.finished_at = utc_now()
        self.record.duration_seconds = round(time.perf_counter() - self._t0, 3)  # type: ignore[attr-defined]
        if exc_type is not None:
            self.record.verdict = "FAIL"
            self.record.notes = f"{exc_type.__name__}: {exc}"
        elif self.record.verdict == "NOT_RUN":
            self.record.verdict = "PASS"
        self.record.write(self.out_dir)
        (self.out_dir / "metrics.json").write_text(
            json.dumps(self.record.metrics, ensure_ascii=False, indent=2), encoding="utf-8"
        )
