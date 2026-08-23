# monitoring/metrics.py
"""Metrics definitions for Zecpath AI system.

Provides a simple in‑memory metric registry that can be hooked into a monitoring
backend (Prometheus, Grafana, etc.). Each metric records a value and optional
metadata such as unit and description.
"""

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Any
import time

@dataclass
class Metric:
    """A generic metric that can track numeric values.

    Attributes
    ----------
    name: str
        Unique metric identifier.
    description: str
        Human‑readable description.
    unit: str
        Unit of measurement (e.g., ``ms``, ``percent``).
    _values: List[float] = field(default_factory=list, init=False, repr=False)
    _last_updated: float = field(default=0.0, init=False, repr=False)
    """

    name: str
    description: str
    unit: str = ""
    _update_func: Callable[[], float] | None = None

    def record(self, value: float) -> None:
        """Record a new measurement.

        Parameters
        ----------
        value: float
            Measured value to store.
        """
        self._values.append(value)
        self._last_updated = time.time()

    def gauge(self) -> float:
        """Return the most recent value, or ``0`` if none recorded."""
        return self._values[-1] if self._values else 0.0

    def average(self) -> float:
        """Return the arithmetic mean of all recorded values."""
        return sum(self._values) / len(self._values) if self._values else 0.0

    def p95(self) -> float:
        """Return the 95th percentile (approximate)."""
        if not self._values:
            return 0.0
        sorted_vals = sorted(self._values)
        idx = int(0.95 * (len(sorted_vals) - 1))
        return sorted_vals[idx]

    def reset(self) -> None:
        """Clear all recorded data."""
        self._values.clear()
        self._last_updated = 0.0

# Registry of common metrics used throughout the system
METRICS: Dict[str, Metric] = {
    "latency_ms": Metric(
        name="latency_ms",
        description="API request latency in milliseconds",
        unit="ms",
    ),
    "accuracy_percent": Metric(
        name="accuracy_percent",
        description="Overall pipeline accuracy",
        unit="percent",
    ),
    "failure_rate_percent": Metric(
        name="failure_rate_percent",
        description="Percentage of failed requests",
        unit="percent",
    ),
    "success_rate_percent": Metric(
        name="success_rate_percent",
        description="Percentage of successful requests",
        unit="percent",
    ),
}

def record_metric(name: str, value: float) -> None:
    """Helper to record a metric by name.
    Raises ``KeyError`` if the metric is not registered.
    """
    if name not in METRICS:
        raise KeyError(f"Metric '{name}' not registered")
    METRICS[name].record(value)

if __name__ == "__main__":
    # Demonstrate recording a few latency samples and computing p95
    import random
    for _ in range(20):
        latency = random.uniform(80, 250)
        record_metric("latency_ms", latency)
    print("Recorded latencies, p95 =", METRICS["latency_ms"].p95())
