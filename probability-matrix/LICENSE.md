# License

CC0 1.0 Universal (public domain dedication), since 2026-12-16 by owner decision. The full legal code is in the repository root `LICENSE`.

The Cultural Commons License text that stood here is kept word for word in the root `LICENSE_HISTORY.md`. The cultural attribution in each pattern's `audit_metadata` and the consent levels used by the system are part of how it works and are unchanged.


<!-- code-examples -->
## Example Code

### Python Usage

```python
import json

# Probability matrix for manipulation detection
def build_probability-matrix(signals):
    """Build a probability matrix from observed signals."""
    n = len(signals)
    matrix = [[0.0] * n for _ in range(n)]

    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[i][j] = signals[i].get("confidence", 0.5)
            else:
                # Co-occurrence probability
                matrix[i][j] = min(
                    signals[i].get("confidence", 0.5),
                    signals[j].get("confidence", 0.5)
                ) * 0.8

    return matrix

signals = [
    {"name": "authority_layering", "confidence": 0.7},
    {"name": "social_proof", "confidence": 0.6},
    {"name": "temporal_pressure", "confidence": 0.4},
]
matrix = build_probability-matrix(signals)
for row in matrix:
    print([f"{v:.2f}" for v in row])
```

### Sensor Definition Example

```json
{
  "id": "general_sensor",
  "name": "License",
  "purpose": "General-purpose detection sensor",
  "signals": [
    {
      "name": "primary_signal",
      "weight": 0.6,
      "description": "Primary detection signal"
    },
    {
      "name": "secondary_signal",
      "weight": 0.4,
      "description": "Secondary validation signal"
    }
  ],
  "scoring": {"aggregation": "weighted_mean"},
  "thresholds": {"concern": 0.20, "notice": 0.40, "healthy": 0.70},
  "provenance": {
    "sources": ["probability-matrix/LICENSE.md"],
    "community_feedback": []
  }
}
```
