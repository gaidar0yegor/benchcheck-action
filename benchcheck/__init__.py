"""benchcheck: heuristic honesty checks for benchmark scripts in CI."""
from .checker import Finding, check_path, check_source, summary_table

__all__ = ["Finding", "check_path", "check_source", "summary_table"]
__version__ = "0.1.0"
