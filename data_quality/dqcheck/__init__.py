"""dqcheck: profile a table and run data-quality checks, with a markdown report."""
from .checks import (
    CheckResult,
    check_duplicates,
    check_freshness,
    check_nulls,
    check_range,
    run_checks,
)
from .profile import profile

__all__ = ["CheckResult", "check_duplicates", "check_freshness", "check_nulls", "check_range", "profile", "run_checks"]
