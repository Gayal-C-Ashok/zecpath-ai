# monitoring/alert_rules.py
"""Alerting rules for Zecpath AI system.

Defines simple threshold‑based alerts that can be evaluated against the metrics
registry defined in :pymod:`monitoring.metrics`.
"""

from typing import Dict, Callable
from monitoring.metrics import METRICS

# Define alert condition functions – they return ``True`` when the alert should fire.
ALERT_CONDITIONS: Dict[str, Callable[[], bool]] = {
    "high_latency": lambda: METRICS["latency_ms"].p95() > 3000,  # ms > 3s
    "failure_rate": lambda: METRICS["failure_rate_percent"].average() > 2.0,
    "low_success_rate": lambda: METRICS["success_rate_percent"].average() < 95.0,
}

def evaluate_alerts() -> Dict[str, bool]:
    """Evaluate all alert conditions.

    Returns
    -------
    dict
        Mapping from alert name to boolean indicating whether the alert is active.
    """
    return {name: cond() for name, cond in ALERT_CONDITIONS.items()}

if __name__ == "__main__":
    # Simulate some metric recordings for demonstration purposes.
    import random
    # Record random latencies (ms)
    for _ in range(50):
        METRICS["latency_ms"].record(random.uniform(50, 5000))
    # Record random failure / success rates
    METRICS["failure_rate_percent"].record(random.uniform(0, 5))
    METRICS["success_rate_percent"].record(random.uniform(90, 100))
    alerts = evaluate_alerts()
    import json, pathlib
    out_path = pathlib.Path("data/processed_data/day61_alert_sample.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(alerts, indent=2))
    print(f"Alert evaluation written to {out_path}")
