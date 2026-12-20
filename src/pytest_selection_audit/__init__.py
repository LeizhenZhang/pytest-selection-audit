"""Audit offline test selections against complete baseline and full-suite evidence."""

__version__ = "0.1.0"

from .evaluate import SelectionReport, evaluate

__all__ = ["SelectionReport", "evaluate"]
