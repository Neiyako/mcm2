"""MCM 2.0 research infrastructure package."""

__version__ = "2.0.0"

from . import core, data, stats, models, validation, optimization, algorithms, plotting, report, workflow

__all__ = [
    "core", "data", "stats", "models", "validation", "optimization",
    "algorithms", "plotting", "report", "workflow", "__version__",
]
